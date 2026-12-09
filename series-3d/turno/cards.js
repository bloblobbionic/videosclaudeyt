const CARDS = {
  rules(ctx, c, lt, t, h) {
    const { W, FONT, rrect } = h; ctx.save(); ctx.translate(W / 2, 1160); ctx.scale(.86,.86); ctx.rotate(-0.035);
    ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 40; ctx.fillStyle = '#efe8d4'; ctx.fillRect(-430, -560, 860, 1120); ctx.shadowBlur = 0;
    ctx.fillStyle = 'rgba(120,140,200,.25)'; for (let y = -430; y < 540; y += 62) ctx.fillRect(-430, y, 860, 3);
    ctx.fillStyle = '#c0392b'; ctx.fillRect(-340, -560, 4, 1120);
    ctx.fillStyle = '#1d2b6b'; ctx.textBaseline = 'alphabetic';
    ctx.font = `800 46px ${FONT}`; ctx.fillText('NORMAS DEL TURNO DE NOCHE', -390, -470);
    ctx.font = `italic 600 36px ${FONT}`; ctx.fillText('Cúmplelas todas. — Bruno', -390, -420);
    const R = ['A partir de las 2:00, se atiende solo por la ventanilla.', 'No rellenes la cafetera después de las 3.', 'Si suena el teléfono del baño, NO lo cojas.',
      'Los camiones blancos no pagan. Déjalos irse.', 'Hay 6 surtidores. Si ves a alguien en el 7, no le mires.', 'No apagues nunca la luz del escaparate.', 'NUNCA ABRAS LA PUERTA.'];
    let y = -330;
    R.forEach((r, i) => {
      const n = i + 1; const words = (n + '. ' + r).split(' '); ctx.font = (n === 7 ? `900 50px ` : `600 38px `) + FONT;
      const rows = h.wrapWords(words.map(w => ({ w })), 780, ctx.font);
      if (c.hl === n) { ctx.fillStyle = 'rgba(255,220,0,.55)'; ctx.fillRect(-400, y - 40, 820, rows.length * 56 + 8); }
      ctx.fillStyle = n === 7 ? '#a01010' : '#1d2b6b';
      rows.forEach((rw, j) => ctx.fillText(rw.map(z => z.w).join(' '), -390, y + j * 56));
      if (n === 7 && (c.ul || 0) > 0) { const k = Math.min(1, lt / .8); ctx.fillRect(-390, y + 14, 700 * k, 6); if (c.ul > 1) ctx.fillRect(-390, y + 30, 700 * Math.max(0, Math.min(1, (lt - .5) / .8)), 6); }
      y += rows.length * 56 + 34;
    });
    if (c.cross) { ctx.strokeStyle = '#111'; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-390, y - 70); ctx.lineTo(320, y - 85); ctx.stroke();
      ctx.font = `italic 700 40px ${FONT}`; ctx.fillStyle = '#111'; ctx.fillText('mentira. ábrele.', 60, y + 10); }
    ctx.restore();
  },
  phone(ctx, c, lt, t, h) {
    const { W, FONT, rrect } = h; const sx = Math.sin(t * 60) * (c.vib ? 6 : 0);
    ctx.save(); ctx.translate(W / 2 + sx, 1120); ctx.rotate(.04);
    ctx.fillStyle = '#c99a7a'; ctx.beginPath(); ctx.ellipse(0, 640, 470, 330, 0, 0, 7); ctx.fill();
    ctx.fillStyle = '#0b0b0e'; rrect(-300, -560, 600, 1200, 70); ctx.fill();
    const g = ctx.createLinearGradient(0, -520, 0, 600); g.addColorStop(0, '#1e2a44'); g.addColorStop(1, '#0d1220');
    ctx.fillStyle = g; rrect(-275, -535, 550, 1150, 55); ctx.fill();
    ctx.textAlign = 'center'; ctx.fillStyle = 'rgba(255,255,255,.7)'; ctx.font = `600 34px ${FONT}`; ctx.fillText(c.sub || 'llamada entrante', 0, -360);
    ctx.fillStyle = '#fff'; ctx.font = `800 72px ${FONT}`; ctx.fillText(c.name || 'JEFE', 0, -270);
    ctx.fillStyle = '#5b6b8c'; ctx.beginPath(); ctx.arc(0, -60, 110, 0, 7); ctx.fill(); ctx.fillStyle = '#fff'; ctx.font = `800 100px ${FONT}`; ctx.fillText((c.name || 'J')[0], 0, -25);
    if (c.talk) { ctx.fillStyle = 'rgba(255,255,255,.8)'; ctx.font = `600 40px ${FONT}`; ctx.fillText('00:0' + Math.min(9, Math.floor(lt)), 0, 160); }
    else { ctx.fillStyle = '#e74c3c'; ctx.beginPath(); ctx.arc(-140, 400, 70, 0, 7); ctx.fill(); ctx.fillStyle = '#2ecc71'; ctx.beginPath(); ctx.arc(140, 400, 70, 0, 7); ctx.fill(); }
    ctx.textAlign = 'left'; ctx.restore();
  },
};
