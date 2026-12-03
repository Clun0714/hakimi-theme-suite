const btn = document.getElementById('toggleBtn');
const perfBtn = document.getElementById('perfBtn');
let enabled = true;
let perfMode = false;

function render() {
  btn.textContent = enabled ? '✦ 星轨皮肤：已开启' : '✧ 原版 Gemini（点击开启）';
  btn.classList.toggle('off', !enabled);
  perfBtn.textContent = perfMode ? '⚡ 性能模式：已开启（低 GPU）' : '✨ 动效模式（点击切 ⚡ 性能）';
  perfBtn.classList.toggle('active', perfMode);
  perfBtn.classList.toggle('off', !perfMode);
}

chrome.storage.local.get(['hakimiEnabled', 'hakimiPerfMode'], (res) => {
  enabled = typeof res.hakimiEnabled === 'boolean' ? res.hakimiEnabled : true;
  perfMode = typeof res.hakimiPerfMode === 'boolean' ? res.hakimiPerfMode : false;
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
