# Playwright E2E 테스트 스크립트

## 설치

```bash
cd /Users/magic/work/demo/chat
npm init -y
npm install -D @playwright/test
npx playwright install chromium
```

## 테스트 파일 생성

`tests/e2e.spec.js` 파일을 생성하세요:

```javascript
// tests/e2e.spec.js
const { test, expect } = require('@playwright/test');

// 테스트 전에 서버들이 실행 중이어야 함:
// - Ollama: http://localhost:11434
// - Backend: http://localhost:8000
// - Frontend: http://localhost:5173
// - PostgreSQL: docker-compose up -d

test.describe('AI Chat Interface E2E Tests', () => {

  test.beforeEach(async ({ page }) => {
    // 각 테스트 전에 새로고침
    await page.goto('http://localhost:5173');
    await page.waitForLoadState('networkidle');
  });

  // ============================================
  // User Story 1: Ask Question and Get Answer
  // ============================================

  test('US1: Should display welcome message on empty state', async ({ page }) => {
    // 빈 상태 확인
    await expect(page.locator('text=Welcome to AI Chat!')).toBeVisible();
    await expect(page.locator('text=Ask me anything to get started')).toBeVisible();
  });

  test('US1: Should send message and receive AI response', async ({ page }) => {
    // 메시지 입력
    const input = page.locator('textarea[placeholder*="Ask me anything"]');
    await input.fill('What is 2+2?');

    // Send 버튼 클릭
    await page.locator('button:has-text("Send")').click();

    // 사용자 메시지 표시 확인
    await expect(page.locator('.message-user')).toBeVisible({ timeout: 2000 });
    await expect(page.locator('.message-user >> text=What is 2+2?')).toBeVisible();

    // 로딩 인디케이터 확인
    await expect(page.locator('text=AI is thinking...')).toBeVisible();

    // AI 응답 대기 (최대 70초 - Ollama는 느릴 수 있음)
    await expect(page.locator('.message-ai')).toBeVisible({ timeout: 70000 });

    // AI 메시지에 "4" 포함 확인
    const aiMessage = page.locator('.message-ai').first();
    await expect(aiMessage).toContainText(/4/);
  });

  test('US1: Should show timestamps on messages', async ({ page }) => {
    // 메시지 전송
    await page.locator('textarea').fill('Hello');
    await page.locator('button:has-text("Send")').click();

    // 타임스탬프 확인
    await expect(page.locator('.message-timestamp').first()).toBeVisible({ timeout: 5000 });
  });

  test('US1: Should prevent sending empty messages', async ({ page }) => {
    // Send 버튼이 비활성화되어 있는지 확인
    const sendButton = page.locator('button:has-text("Send")');
    await expect(sendButton).toBeDisabled();

    // 공백만 입력
    await page.locator('textarea').fill('   ');
    await expect(sendButton).toBeDisabled();
  });

  test('US1: Enter key should send message', async ({ page }) => {
    const input = page.locator('textarea');
    await input.fill('Test message');
    await input.press('Enter');

    // 메시지가 전송되었는지 확인
    await expect(page.locator('.message-user >> text=Test message')).toBeVisible({ timeout: 5000 });
  });

  test('US1: Shift+Enter should add new line', async ({ page }) => {
    const input = page.locator('textarea');
    await input.fill('Line 1');
    await input.press('Shift+Enter');
    await input.type('Line 2');

    // textarea 값에 줄바꿈 포함 확인
    const value = await input.inputValue();
    expect(value).toContain('Line 1\nLine 2');
  });

  test('US1: Esc key should clear input', async ({ page }) => {
    const input = page.locator('textarea');
    await input.fill('Some text');
    await input.press('Escape');

    // 입력창이 비워졌는지 확인
    await expect(input).toHaveValue('');
  });

  // ============================================
  // User Story 2: View Conversation History
  // ============================================

  test('US2: Should persist conversation after page refresh', async ({ page }) => {
    // 메시지 전송
    await page.locator('textarea').fill('Remember this: apple');
    await page.locator('button:has-text("Send")').click();

    // AI 응답 대기
    await expect(page.locator('.message-ai')).toBeVisible({ timeout: 70000 });

    // 페이지 새로고침
    await page.reload();
    await page.waitForLoadState('networkidle');

    // 이전 메시지 확인
    await expect(page.locator('text=Remember this: apple')).toBeVisible({ timeout: 5000 });
  });

  test('US2: Should auto-scroll to latest message', async ({ page }) => {
    // 여러 메시지 전송 (빠르게)
    for (let i = 1; i <= 3; i++) {
      await page.locator('textarea').fill(`Message ${i}`);
      await page.locator('button:has-text("Send")').click();
      await page.waitForTimeout(1000); // 전송 간격
    }

    // 최신 메시지가 보이는지 확인
    await expect(page.locator('text=Message 3')).toBeVisible({ timeout: 5000 });
  });

  test('US2: Should display messages in chronological order', async ({ page }) => {
    // 2개 메시지 전송
    await page.locator('textarea').fill('First message');
    await page.locator('button:has-text("Send")').click();
    await page.waitForTimeout(2000);

    await page.locator('textarea').fill('Second message');
    await page.locator('button:has-text("Send")').click();

    // 모든 사용자 메시지 가져오기
    const messages = page.locator('.message-user');
    const firstMessage = messages.nth(0);
    const secondMessage = messages.nth(1);

    await expect(firstMessage).toContainText('First message');
    await expect(secondMessage).toContainText('Second message');
  });

  // ============================================
  // User Story 3: Start New Conversation
  // ============================================

  test('US3: Should show New Conversation button when messages exist', async ({ page }) => {
    // 메시지 전송
    await page.locator('textarea').fill('Test');
    await page.locator('button:has-text("Send")').click();
    await page.waitForTimeout(2000);

    // New Conversation 버튼 확인
    const newConvButton = page.locator('button:has-text("New Conversation")');
    await expect(newConvButton).toBeEnabled({ timeout: 5000 });
  });

  test('US3: Should disable New Conversation button when empty', async ({ page }) => {
    // 빈 상태에서 버튼이 비활성화되어 있는지 확인
    const newConvButton = page.locator('button:has-text("New Conversation")');
    await expect(newConvButton).toBeDisabled();
  });

  test('US3: Should show confirmation dialog on New Conversation', async ({ page }) => {
    // 메시지 전송
    await page.locator('textarea').fill('Test message');
    await page.locator('button:has-text("Send")').click();
    await page.waitForTimeout(2000);

    // 확인 대화상자 이벤트 리스너 설정
    page.on('dialog', dialog => {
      expect(dialog.message()).toContain('새 대화');
      dialog.dismiss(); // 취소
    });

    // New Conversation 클릭
    await page.locator('button:has-text("New Conversation")').click();

    // 메시지가 여전히 있는지 확인
    await expect(page.locator('text=Test message')).toBeVisible();
  });

  test('US3: Should clear conversation on confirmed New Conversation', async ({ page }) => {
    // 메시지 전송
    await page.locator('textarea').fill('Old message');
    await page.locator('button:has-text("Send")').click();
    await page.waitForTimeout(2000);

    // 확인 대화상자에서 확인 클릭
    page.on('dialog', dialog => dialog.accept());

    // New Conversation 클릭
    await page.locator('button:has-text("New Conversation")').click();

    // 빈 상태 메시지 확인
    await expect(page.locator('text=Welcome to AI Chat!')).toBeVisible({ timeout: 2000 });
    await expect(page.locator('text=Old message')).not.toBeVisible();
  });

  // ============================================
  // 에러 처리 테스트
  // ============================================

  test('Error: Should show error message when backend is down', async ({ page }) => {
    // 백엔드를 중지한 상태에서 실행해야 함
    // 이 테스트는 수동으로 백엔드를 중지하고 실행

    // 잘못된 백엔드 URL로 테스트하려면 환경 변수 수정 필요
    test.skip(); // 일반적으로는 스킵
  });

  // ============================================
  // 접근성 테스트
  // ============================================

  test('A11y: Should have proper ARIA labels', async ({ page }) => {
    // 입력창 aria-label 확인
    const input = page.locator('textarea[aria-label="Message input"]');
    await expect(input).toBeVisible();

    // Send 버튼 aria-label 확인
    const sendButton = page.locator('button[aria-label="Send message"]');
    await expect(sendButton).toBeVisible();
  });

  test('A11y: Should be keyboard navigable', async ({ page }) => {
    // Tab으로 포커스 이동
    await page.keyboard.press('Tab');

    // 입력창에 포커스
    const input = page.locator('textarea');
    await expect(input).toBeFocused();

    // Tab으로 버튼으로 이동
    await page.keyboard.press('Tab');
    const sendButton = page.locator('button:has-text("Send")');
    await expect(sendButton).toBeFocused();
  });

  // ============================================
  // 반응형 디자인 테스트
  // ============================================

  test('Responsive: Should work on mobile viewport', async ({ page }) => {
    // 모바일 뷰포트로 변경
    await page.setViewportSize({ width: 375, height: 667 });

    // UI 요소들이 여전히 보이는지 확인
    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('textarea')).toBeVisible();
    await expect(page.locator('button:has-text("Send")')).toBeVisible();
  });

  test('Responsive: Should work on tablet viewport', async ({ page }) => {
    // 태블릿 뷰포트로 변경
    await page.setViewportSize({ width: 768, height: 1024 });

    await expect(page.locator('h1')).toBeVisible();
    await expect(page.locator('textarea')).toBeVisible();
  });

  // ============================================
  // 시각적 구분 테스트
  // ============================================

  test('Visual: User and AI messages should be visually distinct', async ({ page }) => {
    // 메시지 전송
    await page.locator('textarea').fill('User message');
    await page.locator('button:has-text("Send")').click();

    // AI 응답 대기
    await expect(page.locator('.message-ai')).toBeVisible({ timeout: 70000 });

    // 사용자 메시지 스타일 확인
    const userMessage = page.locator('.message-user').first();
    const userBgColor = await userMessage.evaluate(el =>
      window.getComputedStyle(el).backgroundColor
    );

    // AI 메시지 스타일 확인
    const aiMessage = page.locator('.message-ai').first();
    const aiBgColor = await aiMessage.evaluate(el =>
      window.getComputedStyle(el).backgroundColor
    );

    // 배경색이 다른지 확인
    expect(userBgColor).not.toBe(aiBgColor);
  });

});

// ============================================
// API 테스트 (선택)
// ============================================

test.describe('Backend API Tests', () => {

  test('API: POST /api/chat should create conversation', async ({ request }) => {
    const response = await request.post('http://localhost:8000/api/chat', {
      data: {
        conversation_id: null,
        content: 'API test message'
      }
    });

    expect(response.status()).toBe(200);
    const data = await response.json();

    expect(data).toHaveProperty('conversation_id');
    expect(data).toHaveProperty('user_message');
    expect(data).toHaveProperty('ai_message');
    expect(data.user_message.content).toBe('API test message');
  });

  test('API: GET /api/conversations/{id}/messages should return messages', async ({ request }) => {
    // 먼저 메시지 생성
    const createResponse = await request.post('http://localhost:8000/api/chat', {
      data: {
        conversation_id: null,
        content: 'Test'
      }
    });
    const { conversation_id } = await createResponse.json();

    // 메시지 조회
    const response = await request.get(
      `http://localhost:8000/api/conversations/${conversation_id}/messages`
    );

    expect(response.status()).toBe(200);
    const data = await response.json();

    expect(data).toHaveProperty('messages');
    expect(data).toHaveProperty('total');
    expect(data.messages.length).toBeGreaterThan(0);
  });

});
```

## playwright.config.js

프로젝트 루트에 `playwright.config.js` 생성:

```javascript
// playwright.config.js
const { defineConfig, devices } = require('@playwright/test');

module.exports = defineConfig({
  testDir: './tests',
  timeout: 90000, // Ollama는 느릴 수 있음
  expect: {
    timeout: 10000
  },
  fullyParallel: false, // 순차 실행 (대화 상태 관리)
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: 1, // 단일 워커 (localStorage 충돌 방지)
  reporter: 'html',
  use: {
    baseURL: 'http://localhost:5173',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],

  webServer: {
    // 자동으로 프론트엔드 서버 시작 (선택)
    // command: 'cd frontend && npm run dev',
    // url: 'http://localhost:5173',
    // reuseExistingServer: !process.env.CI,
  },
});
```

## 테스트 실행

```bash
# 모든 테스트 실행
npx playwright test

# 특정 테스트만 실행
npx playwright test tests/e2e.spec.js

# UI 모드로 실행
npx playwright test --ui

# 헤드풀 모드 (브라우저 보기)
npx playwright test --headed

# 리포트 보기
npx playwright show-report
```

## 주의사항

1. **사전 준비 필수**:
   - Ollama 실행 (`ollama serve`)
   - PostgreSQL 실행 (`docker-compose up -d`)
   - 백엔드 실행 (`uv run uvicorn app.main:app --reload`)
   - 프론트엔드 실행 (`npm run dev`)

2. **타임아웃 설정**:
   - Ollama는 10-60초 걸릴 수 있어 타임아웃을 길게 설정

3. **순차 실행**:
   - localStorage 상태 충돌 방지를 위해 workers: 1 설정

4. **대화 초기화**:
   - 각 테스트 전에 localStorage 클리어 또는 새 대화 시작

---

**이제 테스트를 실행하여 모든 기능이 정상 작동하는지 확인하세요!** 🧪
