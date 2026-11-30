"use strict";
var MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
var KWP_PER_M2 = 0.20 * 0.90;
var $ = function (id) { return document.getElementById(id); };
var fmt = function (x, d) { return x.toLocaleString("en-IN", { maximumFractionDigits: d || 0, minimumFractionDigits: d || 0 }); };
var title = function (s) { return s.charAt(0).toUpperCase() + s.slice(1); };
var D;

function pick(c, tilt, face) {
  if (tilt === "best" && face === "best") return { y: c.best, tilt: c.best.tilt, az: c.best.azimuth, note: "best tilt and direction" };
  // the page only has PVGIS answers for 0-40 degree tilts and five directions
  var f = face === "best" ? "south" : face;
  var t = tilt;
  if (t === "best") {
    var bestT = D.tilts[0];
    D.tilts.forEach(function (x) { if (c.grid[x + "|" + f].annual > c.grid[bestT + "|" + f].annual) bestT = x; });
    t = bestT;
  }
  return { y: c.grid[t + "|" + f], tilt: +t, face: f, note: (tilt === "best" ? "best of 0-40 degrees" : t + " degrees") + ", facing " + f };
}

function chart(monthly) {
  var svg = $("chart"), W = 640, H = 240, top = Math.max.apply(null, monthly), bw = 36, gap = (W - 40 - 12 * bw) / 11;
  var parts = ['<title id="chartTitle">Monthly yield in kWh</title>'];
  parts.push('<line x1="40" x2="640" y1="200" y2="200"/>');
  monthly.forEach(function (v, i) {
    var h = top ? 170 * v / top : 0, x = 40 + i * (bw + gap);
    parts.push('<rect class="bar" x="' + x.toFixed(1) + '" y="' + (200 - h).toFixed(1) + '" width="' + bw + '" height="' + h.toFixed(1) + '"><title>' + MONTHS[i] + ": " + fmt(v) + ' kWh</title></rect>');
    parts.push('<text x="' + (x + bw / 2).toFixed(1) + '" y="220" text-anchor="middle">' + MONTHS[i] + "</text>");
    parts.push('<text x="' + (x + bw / 2).toFixed(1) + '" y="' + (194 - h).toFixed(1) + '" text-anchor="middle">' + fmt(v) + "</text>");
  });
  svg.innerHTML = parts.join("");
}

function update() {
  var c = D.cities[$("city").value], by = $("by").value, size = parseFloat($("size").value);
  $("sizeLabel").textContent = by === "area" ? "Usable roof area (m²)" : "Panel power (kWp)";
  if (!(size > 0)) { $("annual").textContent = "–"; $("facts").textContent = "Enter a size above zero."; return; }
  var kwp = by === "area" ? size * KWP_PER_M2 : size;
  var p = pick(c, $("tilt").value, $("face").value);
  var monthly = p.y.monthly.map(function (m) { return m * kwp; }), annual = p.y.annual * kwp, sd = p.y.sd * kwp;
  var lo = monthly.indexOf(Math.min.apply(null, monthly)), hi = monthly.indexOf(Math.max.apply(null, monthly));
  var co2 = annual * D.grid["india-average"];
  $("sys").textContent = title($("city").value) + " · " + fmt(kwp, 2) + " kWp" + (by === "area" ? " on " + fmt(size) + " m²" : "") + " · " + p.note;
  $("annual").textContent = fmt(annual);
  $("facts").textContent = "Strongest month " + MONTHS[hi] + " (" + fmt(monthly[hi]) + " kWh), weakest " + MONTHS[lo] + " (" + fmt(monthly[lo]) + " kWh). Year to year it varies by about ±" + fmt(sd) + " kWh.";
  chart(monthly);
  var rows = [
    ["Grid CO2 avoided", fmt(co2) + " kg a year (" + fmt(co2 / 1000, 1) + " tonnes)"],
    ["Per kWp", fmt(p.y.annual) + " kWh a year; the best orientation here gives " + fmt(c.best.annual) + " (" + fmt(100 * p.y.annual / c.best.annual) + "%)"],
  ];
  var use = parseFloat($("use").value);
  if (use > 0) {
    var share = Math.min(1, annual / (12 * use));
    rows.push(["Your use", fmt(12 * use) + " kWh a year. These panels match " + fmt(100 * share) + "% of it over the year."]);
    rows.push(["To match it", "about " + fmt(12 * use / p.y.annual, 1) + " kWp" + (by === "area" ? " (" + fmt(12 * use / p.y.annual / KWP_PER_M2) + " m² of roof)" : "") + " at this orientation"]);
  }
  rows.push(["Weather data", c.weather + ", PVGIS 5.3"]);
  $("detail").innerHTML = rows.map(function (r) { return "<dt>" + r[0] + "</dt><dd>" + r[1] + "</dd>"; }).join("");
}

fetch("data.json").then(function (r) { return r.json(); }).then(function (data) {
  D = data;
  var names = Object.keys(D.cities);
  $("city").innerHTML = names.map(function (n) { return '<option value="' + n + '">' + title(n) + "</option>"; }).join("");
  var tb = document.querySelector("#cities tbody");
  names.slice().sort(function (a, b) { return D.cities[b].best.annual - D.cities[a].best.annual; }).forEach(function (n) {
    var b = D.cities[n].best, lo = b.monthly.indexOf(Math.min.apply(null, b.monthly));
    tb.insertAdjacentHTML("beforeend", "<tr><td>" + title(n) + "</td><td>" + fmt(b.annual) + "</td><td>" + b.tilt + "°</td><td>" + MONTHS[lo] + "</td><td>" + fmt(b.annual * D.grid["india-average"]) + "</td></tr>");
  });
  ["city", "by", "size", "face", "tilt", "use"].forEach(function (id) { $(id).addEventListener("input", update); });
  $("by").addEventListener("change", function () { $("size").value = $("by").value === "area" ? 30 : 3; update(); });
  update();
});
