import json
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.symptom import Symptom, SymptomQuestion
from app.models.syndrome import SyndromeType, SyndromeRule, DiagnosisRecord


class DiagnosisEngine:
    """基于中医辨证规则引擎的证型推断算法"""

    @staticmethod
    async def evaluate(
        user_id: str,
        symptom_id: str,
        answers: dict[str, str | list[str]],
        db: AsyncSession,
    ) -> list[dict]:
        # 加载所有证型规则（按证型分组）
        rules_result = await db.execute(
            select(SyndromeRule).join(SyndromeType)
        )
        all_rules = rules_result.scalars().all()

        syndromes_result = await db.execute(select(SyndromeType))
        syndromes = {s.id: s for s in syndromes_result.scalars().all()}

        rules_by_syndrome: dict[str, dict[str, list[SyndromeRule]]] = {}
        for rule in all_rules:
            sid = rule.syndrome_type_id
            if sid not in rules_by_syndrome:
                rules_by_syndrome[sid] = {"necessary": [], "sufficient": [], "exclusion": []}
            rules_by_syndrome[sid][rule.rule_type].append(rule)

        # 获取问题信息以映射 answer -> question
        questions_result = await db.execute(select(SymptomQuestion))
        questions_map = {q.id: q for q in questions_result.scalars().all()}

        results = []

        for syndrome_id, rules_group in rules_by_syndrome.items():
            syndrome = syndromes.get(syndrome_id)
            if not syndrome:
                continue

            # Step 1: 检查必要条件
            necessary_met = True
            for rule in rules_group["necessary"]:
                question = questions_map.get(rule.question_id)
                if not question or not question.options:
                    continue
                answer = answers.get(rule.question_id)
                matched = DiagnosisEngine._check_rule_match(answer, question.options)
                if not matched:
                    necessary_met = False
                    break

            if not necessary_met:
                continue

            # Step 2: 检查排除条件
            excluded = False
            for rule in rules_group["exclusion"]:
                question = questions_map.get(rule.question_id)
                if not question or not question.options:
                    continue
                answer = answers.get(rule.question_id)
                if DiagnosisEngine._check_rule_match(answer, question.options):
                    excluded = True
                    break

            if excluded:
                continue

            # Step 3: 充分条件和加权评分
            raw_score = 0.0
            max_score = 0.0
            matched_rules = []
            sufficient_met_count = 0

            all_syndrome_rules = rules_group["necessary"] + rules_group["sufficient"] + rules_group["exclusion"]

            for rule in all_syndrome_rules:
                max_score += rule.weight
                question = questions_map.get(rule.question_id)
                if not question:
                    continue

                answer = answers.get(rule.question_id)
                if answer is None:
                    continue

                option_scores = question.options or []
                max_option_score = max((o.get("score", 0) for o in option_scores), default=1)

                answer_str = answer if isinstance(answer, str) else ",".join(sorted(answer))
                for opt in option_scores:
                    if str(opt.get("value", "")) == answer_str:
                        score_ratio = opt.get("score", 0) / max(max_option_score, 1)
                        raw_score += rule.weight * score_ratio
                        if rule.rule_type == "sufficient" and opt.get("score", 0) > 0:
                            sufficient_met_count += 1
                        matched_rules.append(rule.id)
                        break

            # Step 4: 置信度计算
            normalized_score = raw_score / max(max_score, 1)
            rules_count = len([r for r in all_syndrome_rules if r.rule_type != "exclusion"])
            rules_met = len(matched_rules)
            confidence = (rules_met / max(rules_count, 1)) * normalized_score
            if sufficient_met_count > 0:
                confidence = min(1.0, confidence + 0.15)

            # Step 5: 生成解释
            explanation = DiagnosisEngine._generate_explanation(
                syndrome, rules_met, rules_count, sufficient_met_count
            )

            results.append({
                "syndrome_type_id": syndrome_id,
                "syndrome_type": syndrome,
                "score": round(normalized_score, 2),
                "max_score": round(max_score, 2),
                "confidence": round(confidence, 2),
                "matched_rules": matched_rules,
                "explanation": explanation,
            })

        # 按评分降序
        results.sort(key=lambda x: x["score"], reverse=True)

        # 保存诊断记录（前3个结果）
        for result in results[:3]:
            record = DiagnosisRecord(
                user_id=user_id,
                symptom_id=symptom_id,
                syndrome_type_id=result["syndrome_type_id"],
                score=result["score"],
                max_score=result["max_score"],
                confidence=result["confidence"],
                matched_rules=result["matched_rules"],
                answers_detail=answers,
                explanation=result["explanation"],
            )
            db.add(record)

        return results

    @staticmethod
    def _check_rule_match(answer: str | list[str] | None, options: list[dict]) -> bool:
        if answer is None:
            return False
        answer_str = answer if isinstance(answer, str) else ",".join(sorted(answer))
        for opt in options:
            if str(opt.get("value", "")) == answer_str and opt.get("score", 0) > 0:
                return True
        return False

    @staticmethod
    def _generate_explanation(syndrome, rules_met: int, rules_count: int, sufficient: int) -> str:
        base = f"{syndrome.name}："
        if sufficient > 0:
            base += f"触发{sufficient}个充分条件，"
        base += f"规则命中率{rules_met}/{rules_count}。"
        if syndrome.description:
            base += f"证型特点：{syndrome.description[:100]}。"
        return base
