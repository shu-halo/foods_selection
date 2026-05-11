#!/bin/bash
# ============================================================
# 药膳食养智能平台 — Docker 镜像构建 & 推送脚本
#
# 用法:
#   export DOCKER_REGISTRY=your-registry  # 例如: docker.io/myuser 或 sealos.hub
#   bash build-and-push.sh
# ============================================================
set -e

REGISTRY=${DOCKER_REGISTRY:-"sealos.hub/yaoshan"}
SERVER_IMAGE="$REGISTRY/yaoshan-server:latest"
CLIENT_IMAGE="$REGISTRY/yaoshan-client:latest"

echo "================================"
echo " 药膳食养智能平台 — 镜像构建"
echo " 仓库: $REGISTRY"
echo "================================"

# 1. 构建前端
echo ""
echo "[1/4] 构建前端..."
cd client
npm install --silent
npm run build
cd ..

# 2. 构建前端 Docker 镜像
echo ""
echo "[2/4] 构建前端镜像: $CLIENT_IMAGE"
docker build \
    -t "$CLIENT_IMAGE" \
    -f docker/Dockerfile.nginx \
    client/

# 3. 构建后端 Docker 镜像
echo ""
echo "[3/4] 构建后端镜像: $SERVER_IMAGE"
docker build \
    -t "$SERVER_IMAGE" \
    -f server/Dockerfile \
    server/

# 4. 推送镜像
echo ""
echo "[4/4] 推送镜像..."
docker push "$CLIENT_IMAGE"
docker push "$SERVER_IMAGE"

echo ""
echo "================================"
echo " 构建完成!"
echo " 前端: $CLIENT_IMAGE"
echo " 后端: $SERVER_IMAGE"
echo "================================"
echo ""
echo "下一步: 运行部署脚本"
echo "  bash deploy-to-sealos.sh"
