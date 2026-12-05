import { defineConfig } from '@playwright/test';
export default defineConfig({
  testDir:'./e2e',workers:1,timeout:45000,
  reporter:[['list']],
  use:{baseURL:'http://127.0.0.1:4281',headless:true,viewport:{width:1366,height:900},
    launchOptions:{executablePath:process.env['PLAYWRIGHT_CHROME_PATH']??'/usr/bin/google-chrome',args:['--no-sandbox']},
    screenshot:'only-on-failure',trace:'retain-on-failure'},
  webServer:{command:'python3 -m http.server 4281 --bind 127.0.0.1 --directory dist/arcade/browser',
    url:'http://127.0.0.1:4281',reuseExistingServer:false,timeout:10000},
});
