# Frontend Dockerfile (Development)
FROM node:18-alpine

# 작업 디렉토리 설정
WORKDIR /app

# package.json과 package-lock.json 복사
COPY package*.json ./

# 의존성 설치
RUN npm install

# 소스 코드 복사
COPY . .

# 포트 노출
EXPOSE 5173

# 환경 변수
ENV VITE_API_URL=http://localhost:8000

# Vite 개발 서버 시작 (host 0.0.0.0으로 설정하여 외부 접근 허용)
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
