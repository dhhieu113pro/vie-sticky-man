function anhVie(cx, cy, r) {
  g.save();
  g.beginPath();
  g.arc(cx, cy, r, 0, 2 * Math.PI);
  g.fillStyle = '#183d42';
  g.fill();
  g.lineWidth = Math.max(2, r * .085);
  g.strokeStyle = '#91dccd';
  g.stroke();
  g.font = `800 ${Math.round(r * .92)}px ${FTT}`;
  g.textAlign = 'center';
  g.textBaseline = 'middle';
  g.fillStyle = '#effcf4';
  g.fillText(VIE_BRAND, cx, cy + r * .055, r * 1.55);
  g.restore();
}

const anhKenh = anhVie;
const tenKenh = () => [VIE_BRAND, ''];
