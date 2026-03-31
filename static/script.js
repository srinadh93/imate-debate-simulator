const startBtn = document.getElementById('startBtn');
const topicInput = document.getElementById('topic');
const roundsInput = document.getElementById('rounds');
const transcriptArea = document.getElementById('transcript');

startBtn.addEventListener('click', async () => {
  const topic = topicInput.value.trim();
  const rounds = Number(roundsInput.value);

  if (!topic) {
    alert('Please enter a debate topic.');
    return;
  }

  transcriptArea.value = 'Running debate...\n';

  try {
    const res = await fetch('/debate/start', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ topic, rounds }),
    });

    if (!res.ok) {
      const body = await res.json();
      transcriptArea.value += 'Error: ' + (body.detail || 'unknown') + '\n';
      return;
    }

    const payload = await res.json();
    transcriptArea.value = '';
    payload.transcript.forEach((line, i) => {
      transcriptArea.value += `${i + 1}. [${line.agent}] ${line.message}\n\n`;
    });
  } catch (err) {
    transcriptArea.value += 'Failed to connect to the API. Is it running?\n' + err;
  }
});
