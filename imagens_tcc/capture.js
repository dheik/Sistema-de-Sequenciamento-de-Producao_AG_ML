const puppeteer = require('puppeteer');

(async () => {
  console.log('Iniciando Puppeteer...');
  const browser = await puppeteer.launch({
    headless: "new",
    defaultViewport: { width: 1440, height: 900 }
  });
  const page = await browser.newPage();
  
  try {
    console.log('Navegando para o frontend local...');
    await page.goto('http://localhost:5173', { waitUntil: 'networkidle0' });
    
    // Esperar um pouco para a página principal carregar
    await new Promise(r => setTimeout(r, 3000));
    
    console.log('Trocando para a aba de Sequenciamento...');
    await page.evaluate(() => {
      const buttons = Array.from(document.querySelectorAll('button'));
      const btn = buttons.find(b => b.textContent.includes('Sequenciamento Inteligente'));
      if (btn) btn.click();
    });
    await new Promise(r => setTimeout(r, 2000));

    // Clicar em Treinar Modelo
    console.log('Verificando se precisa treinar...');
    await page.evaluate(() => {
      const buttons = Array.from(document.querySelectorAll('button'));
      const btnTrain = buttons.find(b => b.textContent.includes('Treinar Modelo'));
      if (btnTrain && !btnTrain.disabled) btnTrain.click();
    });
    
    // Esperar o treino (pode levar alguns segundos)
    await new Promise(r => setTimeout(r, 5000));

    // Clicar em Executar Sequenciamento
    console.log('Executando o AG...');
    await page.evaluate(() => {
      const buttons = Array.from(document.querySelectorAll('button'));
      const btnRun = buttons.find(b => b.textContent.includes('Executar Sequenciamento'));
      if (btnRun && !btnRun.disabled) btnRun.click();
    });
    
    // Esperar a execução do AG terminar e o gráfico renderizar
    console.log('Aguardando os resultados (15s)...');
    await new Promise(r => setTimeout(r, 15000)); 
    
    console.log('Capturando Figura 4 com gráficos (Dashboard de Sequenciamento)...');
    await page.screenshot({ path: 'figura4_dashboard_convergencia.png', fullPage: false });
    
    console.log('Captura corrigida com sucesso!');
  } catch (error) {
    console.error('Erro durante a captura:', error);
  } finally {
    await browser.close();
  }
})();
