#!/bin/bash
# ============================================================
# 药膳食养智能平台 — Sealos 部署脚本
#
# 前置条件:
#   1. 已运行 build-and-push.sh 构建并推送镜像
#   2. 已安装 kubectl 并配置好 Sealos 集群连接
#   3. 修改 deploy/sealos-app.yaml 中的镜像地址和域名
#
# 用法:
#   export DOCKER_REGISTRY=your-registry
#   bash deploy-to-sealos.sh
# ============================================================
set -e

REGISTRY=${DOCKER_REGISTRY:-"sealos.hub/yaoshan"}

echo "================================"
echo " 药膳食养智能平台 — 部署到 Sealos"
echo "================================"

# 替换镜像地址
echo "[1/3] 更新镜像地址..."
if [[ "$OSTYPE" == "darwin"* ]]; then
    sed -i '' "s|YOUR_REGISTRY|$REGISTRY|g" deploy/sealos-app.yaml
else
    sed -i "s|YOUR_REGISTRY|$REGISTRY|g" deploy/sealos-app.yaml
fi

# 部署
echo "[2/3] 应用 Kubernetes 配置..."
kubectl apply -f deploy/sealos-app.yaml

# 等待就绪
echo "[3/3] 等待服务就绪..."
kubectl wait --for=condition=ready pod -l app=yaoshan-server --timeout=120s 2>/dev/null || true
kubectl wait --for=condition=ready pod -l app=yaoshan-client --timeout=120s 2>/dev/null || true

echo ""
echo "================================"
echo " 部署完成!"
echo "================================"
echo ""
echo "查看服务状态:"
echo "  kubectl get pods"
echo "  kubectl get svc"
echo "  kubectl get ingress"
echo ""
echo "获取访问域名:"
echo "  kubectl get ingress yaoshan-ingress -o jsonpath='{.spec.rules[0].host}'"
echo ""
echo "查看后端日志:"
echo "  kubectl logs -l app=yaoshan-server --tail=50"
