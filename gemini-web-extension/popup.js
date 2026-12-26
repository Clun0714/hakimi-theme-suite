const btn = document.getElementById('toggleBtn');
const perfBtn = document.getElementById('perfBtn');
const clarityBtns = Array.from(document.querySelectorAll('.clarity-btn'));
let enabled = true;
let perfMode = false;
let clarity = 1;

function render() {
  btn.textContent = enabled ? '✦ 星轨皮肤：已开启' : '✧ 原版 Gemini（点击开启）';
  btn.classList.toggle('off', !enabled);
  perfBtn.textContent = perfMode ? '⚡ 性能模式：已开启（低 GPU）' : '✨ 动效模式（点击切 ⚡ 性能）';
  perfBtn.classList.toggle('active', perfMode);
  perfBtn.classList.toggle('off', !perfMode);
  clarityBtns.forEach((el) => {
    const val = Number(el.getAttribute('data-clarity'));
    el.classList.toggle('active', Math.abs(val - clarity) < 0.05);
  });
}

chrome.storage.local.get(['hakimiEnabled', 'hakimiPerfMode', 'hakimiClarity'], (res) => {
  enabled = typeof res.hakimiEnabled === 'boolean' ? res.hakimiEnabled : true;
  perfMode = typeof res.hakimiPerfMode === 'boolean' ? res.hakimiPerfMode : false;
  clarity = Number.isFinite(Number(res.hakimiClarity)) ? Number(res.hakimiClarity) : 1;
  render();
});

btn.addEventListener('click', () => {
  enabled = !enabled;
  chrome.storage.local.set({ hakimiEnabled: enabled });
  render();
});

perfBtn.addEventListener('click', () => {
  perfMode = !perfMode;
  chrome.storage.local.set({ hakimiPerfMode: perfMode });
  render();
});

clarityBtns.forEach((el) => {
  el.addEventListener('click', () => {
    const val = Number(el.getAttribute('data-clarity'));
    if (!Number.isFinite(val)) return;
    clarity = val;
    chrome.storage.local.set({ hakimiClarity: val });
    render();
  });
});
