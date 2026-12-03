const btn = document.getElementById('toggleBtn');
let enabled = true;

function render() {
  btn.textContent = enabled ? '✦ 星轨皮肤：已开启' : '✧ 原版 Gemini（点击开启）';
  btn.classList.toggle('off', !enabled);
}

chrome.storage.local.get(['hakimiEnabled'], (res) => {
  enabled = typeof res.hakimiEnabled === 'boolean' ? res.hakimiEnabled : true;
  render();
});

btn.addEventListener('click', () => {
  enabled = !enabled;
  chrome.storage.local.set({ hakimiEnabled: enabled });
  render();
});
