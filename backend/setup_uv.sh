#!/bin/bash
# UV 설정 스크립트

set -e

echo "🚀 Setting up Python environment with UV..."
echo ""

# UV가 설치되어 있는지 확인
if ! command -v uv &> /dev/null
then
    echo "📦 UV not found. Installing UV..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo ""
    echo "✅ UV installed! Please restart your terminal or run:"
    echo "   source \$HOME/.cargo/env"
    echo ""
    exit 0
fi

echo "✅ UV is already installed"
echo ""

# Python 버전 확인
echo "🐍 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Current Python: $python_version"
echo ""

# 가상환경 생성 (이미 있으면 건너뜀)
if [ ! -d ".venv" ]; then
    echo "📁 Creating virtual environment..."
    uv venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi
echo ""

# 의존성 설치
echo "📦 Installing dependencies..."
uv pip install -e .
echo ""

# 개발 의존성 설치
echo "📦 Installing dev dependencies..."
uv pip install -e ".[dev]"
echo ""

echo "✅ Setup complete!"
echo ""
echo "To activate the virtual environment, run:"
echo "   source .venv/bin/activate"
echo ""
echo "To run the application:"
echo "   uv run uvicorn app.main:app --reload"
echo ""
