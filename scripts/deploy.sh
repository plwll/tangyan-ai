#!/bin/bash
# 堂燕AI 一键部署脚本
# 叮咚软件科技（徐州）有限公司

set -e

echo "=========================================="
echo "  堂燕AI — 企业级知识库平台"
echo "  叮咚软件科技（徐州）有限公司"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查Docker
check_docker() {
    if ! command -v docker &> /dev/null; then
        echo -e "${RED}错误: 未安装Docker${NC}"
        echo "请先安装Docker: https://docs.docker.com/engine/install/"
        exit 1
    fi

    if ! command -v docker compose &> /dev/null; then
        echo -e "${RED}错误: 未安装Docker Compose${NC}"
        echo "请先安装Docker Compose v2.26.1+"
        exit 1
    fi

    echo -e "${GREEN}✓ Docker已安装${NC}"
}

# 检查系统资源
check_resources() {
    echo "检查系统资源..."

    # CPU
    CPU_CORES=$(nproc 2>/dev/null || sysctl -n hw.ncpu 2>/dev/null || echo 4)
    if [ "$CPU_CORES" -lt 4 ]; then
        echo -e "${YELLOW}警告: CPU核心数不足 (当前: $CPU_CORES, 推荐: >=4)${NC}"
    else
        echo -e "${GREEN}✓ CPU: $CPU_CORES 核心${NC}"
    fi

    # 内存
    if command -v free &> /dev/null; then
        RAM_GB=$(free -g | awk '/^Mem:/{print $2}')
        if [ "$RAM_GB" -lt 16 ]; then
            echo -e "${YELLOW}警告: 内存不足 (当前: ${RAM_GB}GB, 推荐: >=16GB)${NC}"
        else
            echo -e "${GREEN}✓ 内存: ${RAM_GB}GB${NC}"
        fi
    fi
}

# 设置环境变量
setup_env() {
    echo "配置环境变量..."

    ENV_FILE="docker/tangyan-ai.env"

    if [ ! -f "$ENV_FILE" ]; then
        echo -e "${RED}错误: 未找到环境配置文件${NC}"
        exit 1
    fi

    # 生成随机密码
    MYSQL_PASSWORD=$(openssl rand -hex 16 2>/dev/null || date +%s | sha256sum | head -c 32)
    ES_PASSWORD=$(openssl rand -hex 16 2>/dev/null || date +%s | sha256sum | head -c 32)
    REDIS_PASSWORD=$(openssl rand -hex 16 2>/dev/null || date +%s | sha256sum | head -c 32)
    MINIO_PASSWORD=$(openssl rand -hex 16 2>/dev/null || date +%s | sha256sum | head -c 32)

    # 更新密码
    sed -i "s/MYSQL_PASSWORD=.*/MYSQL_PASSWORD=$MYSQL_PASSWORD/" "$ENV_FILE"
    sed -i "s/ES_PASSWORD=.*/ES_PASSWORD=$ES_PASSWORD/" "$ENV_FILE"
    sed -i "s/REDIS_PASSWORD=.*/REDIS_PASSWORD=$REDIS_PASSWORD/" "$ENV_FILE"
    sed -i "s/MINIO_PASSWORD=.*/MINIO_PASSWORD=$MINIO_PASSWORD/" "$ENV_FILE"

    echo -e "${GREEN}✓ 环境配置完成${NC}"
}

# 启动服务
start_services() {
    echo "启动堂燕AI服务..."

    cd docker

    # 使用CPU模式启动
    docker compose -f docker-compose-tangyan.yml --profile cpu up -d

    echo ""
    echo -e "${GREEN}==========================================${NC}"
    echo -e "${GREEN}  堂燕AI 启动成功！${NC}"
    echo -e "${GREEN}==========================================${NC}"
    echo ""
    echo "访问地址: http://localhost"
    echo "API地址: http://localhost:9380"
    echo "管理后台: http://localhost:9381"
    echo ""
    echo "请及时修改默认管理员密码！"
    echo ""
}

# 主流程
main() {
    echo "开始部署堂燕AI..."
    echo ""

    check_docker
    check_resources
    setup_env
    start_services

    echo "部署完成！"
}

main "$@"
