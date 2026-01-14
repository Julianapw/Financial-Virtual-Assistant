
document.addEventListener('DOMContentLoaded', () => {
  const API = 'http://127.0.0.1:5000';

  async function post(path, body) {
    const res = await fetch(`${API}${path}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body)
    });
    // Tente parsear JSON; se vier HTML, mostramos o texto para entender o erro.
    const text = await res.text();
    try {
      const json = JSON.parse(text);
      if (!res.ok) throw new Error(json.error || res.statusText);
      return json;
    } catch (e) {
      console.error('Resposta não-JSON do servidor:', text);
      throw e;
    }
  }

  // FAQ
  const faqBtn = document.getElementById('faqBtn');
  const faqInput = document.getElementById('faqInput');
  const faqResult = document.getElementById('faqResult');

  faqBtn.onclick = async () => {
    const query = (faqInput.value || '').trim();
    if (!query) {
        faqResult.innerHTML = 'Por favor, digite a sua dúvida.';
        return;
    }
    
    faqResult.innerHTML = 'Buscando...';
    
    try {
        const data = await post('/faq/search', { query });
        // Verifique se o backend está retornando "answer" ou "resposta"
        const respostaFinal = data.answer || data.resposta || "Sem resposta disponível";
        
        faqResult.innerHTML = data.error ? data.error : respostaFinal;
    } catch (e) {
        console.error('Erro na requisição:', e);
        faqResult.innerHTML = 'Erro ao buscar informações.';
    }
};


  // Juros compostos
let jcChartInstance = null;
const jcBtn = document.getElementById('jcBtn');
const outJC = document.getElementById('jcResult');

if (jcBtn) {
  jcBtn.onclick = async () => {
    const principal = parseFloat(document.getElementById('jcPrincipal').value || '0');
    const taxa_mensal = parseFloat(document.getElementById('jcTaxa').value || '0');
    const meses = parseInt(document.getElementById('jcMeses').value || '0');
    const aporte_mensal = parseFloat(document.getElementById('jcAporte').value || '0');

    outJC.textContent = 'Calculando...';

    try {
      const data = await post('/calc/juros', { principal, taxa_mensal, meses, aporte_mensal });
      
      if (data.error) {
        outJC.textContent = data.error;
        return;
      }

      // Formatador para Moeda Brasileira
      const brl = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

      // 1. Atualiza a exibição de texto
      outJC.innerHTML = `
        <div style="color: #10b981; font-weight: bold; font-size: 1.2em;">
          Saldo Final: ${brl.format(data.saldo_final)}
        </div>
        <div style="margin-top: 8px; font-size: 0.9em; opacity: 0.8;">
          Total Aportado: ${brl.format(data.total_aportado)} <br>
          Total em Juros: ${brl.format(data.total_juros)} <br>
          <small><em>${data.disclaimer}</em></small>
        </div>
      `;

      // 2. Atualiza o Gráfico (Lógica que estava faltando no seu trecho)
      const labels = data.serie.map(p => `Mês ${p.mes}`);
      const values = data.serie.map(p => p.saldo);
      const ctx = document.getElementById('jcChart').getContext('2d');

      if (jcChartInstance) jcChartInstance.destroy();
      
      jcChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
          labels,
          datasets: [{
            label: 'Evolução do Patrimônio',
            data: values,
            borderColor: '#60a5fa',
            backgroundColor: 'rgba(96,165,250,0.2)',
            fill: true,
            tension: 0.3
          }]
        },
        options: {
          responsive: true,
          plugins: { legend: { display: false } },
          scales: { y: { beginAtZero: true } }
        }
      });

    } catch (e) {
      console.error(e);
      outJC.textContent = 'Erro ao calcular. Verifique os dados.';
    }
  };
}
  // Meta de poupança
const mpBtn = document.getElementById('mpBtn');
const outMP = document.getElementById('mpResult');

if (mpBtn) {
  mpBtn.onclick = async () => {
    const objetivo = parseFloat(document.getElementById('mpObjetivo').value || '0');
    const taxa_mensal = parseFloat(document.getElementById('mpTaxa').value || '0');
    const meses = parseInt(document.getElementById('mpMeses').value || '0');
    
    outMP.textContent = 'Calculando...';
    
    try {
      const data = await post('/calc/meta', { objetivo, taxa_mensal, meses });
      const brl = new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' });

      if (data.error) {
        outMP.textContent = data.error;
        return;
      }

      outMP.innerHTML = `
        <p>Para atingir seu objetivo de <strong>${brl.format(objetivo)}</strong>, 
        você precisa investir mensalmente:</p>
        <h3 style="color: #60a5fa; font-size: 1.5rem;">${brl.format(data.aporte_mensal_necessario)}</h3>
        <small style="opacity: 0.7;"><em>${data.disclaimer}</em></small>
      `;
    } catch (e) {
      console.error(e);
      outMP.textContent = 'Erro ao calcular a meta. Verifique os campos.';
    }
  };
}

  // Price
  const prBtn = document.getElementById('prBtn');
  const outPR = document.getElementById('prResult');
  prBtn && (prBtn.onclick = async () => {
    const principal = parseFloat(document.getElementById('prPrincipal').value || '0');
    const taxa_mensal = parseFloat(document.getElementById('prTaxa').value || '0');
    const parcelas = parseInt(document.getElementById('prParcelas').value || '0');
    outPR.textContent = 'Gerando tabela...';
    try {
      const data = await post('/calc/price', { principal, taxa_mensal, parcelas });
      outPR.textContent = data.error ? data.error : JSON.stringify(data, null, 2);
    } catch (e) {
      console.error(e);
      outPR.textContent = 'Erro ao calcular.';
    }
  });

  // Memória
  const memSave = document.getElementById('memSave');
  const memGet = document.getElementById('memGet');
  const memOut = document.getElementById('memResult');
  memSave && (memSave.onclick = async () => {
    const user_id = document.getElementById('memUser').value || 'anon';
    const key = document.getElementById('memKey').value;
    const value = document.getElementById('memVal').value;
    memOut.textContent = 'Salvando...';
    try {
      const data = await post('/memory/save', { user_id, key, value });
      memOut.textContent = JSON.stringify(data, null, 2);
    } catch (e) {
      console.error(e);
      memOut.textContent = 'Erro ao salvar memória.';
    }
  });
  memGet && (memGet.onclick = async () => {
    const user_id = document.getElementById('memUser').value || 'anon';
    memOut.textContent = 'Carregando...';
    try {
      const data = await post('/memory/get', { user_id });
      memOut.textContent = JSON.stringify(data, null, 2);
    } catch (e) {
      console.error(e);
      memOut.textContent = 'Erro ao recuperar memória.';
    }
  });
});
