/* Lógica del sitio. Sin dependencias. La configuración llega en
   window.SITIO, escrita por construir.py en cada página. */
(function () {
  "use strict";
  var C = window.SITIO || {};
  var esArchivo = location.protocol === "file:";
  function https(u) { return typeof u === "string" && /^https:\/\/[^\s]+$/.test(u); }

  // Base para los enlaces que se copian: el dominio publicado; si no hay,
  // la carpeta actual servida por http; abierto desde el disco, ninguna.
  var base = https(C.dominio) ? C.dominio.replace(/\/?$/, "/")
    : (esArchivo ? "" : location.href.replace(/[#?].*$/, "").replace(/[^\/]*$/, ""));

  var live = document.createElement("p");
  live.className = "sr-only";
  live.setAttribute("aria-live", "polite");
  document.body.appendChild(live);
  function anunciar(t) { live.textContent = t; }

  function esc(v) {
    return String(v == null ? "" : v).replace(/[&<>"']/g, function (m) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[m];
    });
  }
  function aviso(el, html) { if (el) el.innerHTML = '<p class="note">' + html + "</p>"; }

  // Etiquetas para tablas apiladas en pantallas pequeñas
  function etiquetar(raiz) {
    Array.prototype.forEach.call((raiz || document).querySelectorAll(".stack td:not([data-l])"), function (c) {
      var i = 0, p = c;
      while ((p = p.previousElementSibling)) i += (p.colSpan || 1);
      var t = c.closest("table");
      var fila = t && t.tHead && t.tHead.rows[0] ? t.tHead.rows[0] : (t ? t.rows[0] : null);
      var h = fila ? fila.cells[i] : null;
      if (h) c.setAttribute("data-l", h.textContent.trim());
    });
  }
  etiquetar();

  // Botones de copiar
  function copiarRespaldo(texto) {
    var ta = document.createElement("textarea");
    ta.value = texto; ta.setAttribute("readonly", "");
    ta.style.position = "fixed"; ta.style.top = "-1000px";
    document.body.appendChild(ta); ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }
  Array.prototype.forEach.call(document.querySelectorAll(".copy"), function (b) {
    b.addEventListener("click", function () {
      var el = document.getElementById(b.getAttribute("data-t"));
      if (!el) return;
      var texto = (el.innerText || el.textContent || "").trim();
      var enlace = b.getAttribute("data-link");
      if (enlace && base) texto += " " + base + enlace.replace(/^\//, "");
      var previo = b.textContent;
      function listo() {
        b.textContent = "Copiado"; b.classList.add("ok"); anunciar("Texto copiado");
        setTimeout(function () { b.textContent = previo; b.classList.remove("ok"); anunciar(""); }, 2400);
      }
      function fallo() {
        if (copiarRespaldo(texto)) { listo(); return; }
        var r = document.createRange(); r.selectNodeContents(el);
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
        b.textContent = "Texto seleccionado: copia con el teclado";
        anunciar("No se pudo copiar automáticamente; el texto quedó seleccionado");
        setTimeout(function () { b.textContent = previo; }, 3000);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(texto).then(listo, fallo);
      else fallo();
    });
  });

  // CSV con comillas dobles (RFC 4180 básico)
  function parseCSV(texto) {
    var filas = [], fila = [], campo = "", dentro = false;
    texto = String(texto).replace(/^\uFEFF/, "");
    for (var i = 0; i < texto.length; i++) {
      var c = texto[i];
      if (dentro) {
        if (c === '"') { if (texto[i + 1] === '"') { campo += '"'; i++; } else dentro = false; }
        else campo += c;
      } else if (c === '"') dentro = true;
      else if (c === ",") { fila.push(campo); campo = ""; }
      else if (c === "\n") { fila.push(campo); filas.push(fila); fila = []; campo = ""; }
      else if (c !== "\r") campo += c;
    }
    if (campo !== "" || fila.length) { fila.push(campo); filas.push(fila); }
    if (!filas.length) return [];
    var cab = filas.shift().map(function (h) { return h.trim().toLowerCase(); });
    return filas.filter(function (r) { return r.some(function (v) { return String(v).trim() !== ""; }); })
      .map(function (r) { var o = {}; cab.forEach(function (h, k) { o[h] = String(r[k] == null ? "" : r[k]).trim(); }); return o; });
  }
  function cargarCSV(remoto, local) {
    var url = https(remoto) ? remoto : local;
    if (!https(remoto) && esArchivo) return Promise.reject(new Error("archivo"));
    return fetch(url, { cache: "no-cache" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.text();
    }).then(parseCSV);
  }
  // Solo se muestran filas moderadas: si existe la columna «publicado»,
  // debe decir sí/si/x/1/true. Si no existe, la hoja entera se considera moderada.
  // Sin valor afirmativo no se publica. Si la columna falta, la fila NO se muestra:
  // el error seguro es no publicar, nunca exponer un registro sin revisar.
  function moderada(f) {
    if (!("publicado" in f)) return false;
    return /^(s[ií]|x|1|true|verdadero)$/i.test(String(f.publicado).trim());
  }

  var reg = document.getElementById("registro");
  if (reg) {
    cargarCSV(C.registro_csv, "datos/registro.csv").then(function (todas) {
      var filas = todas.filter(moderada).filter(function (x) { return x.fecha; });
      var total = document.getElementById("total");
      if (total) total.textContent = filas.length;
      if (!filas.length) {
        aviso(reg, 'Todavía no hay episodios publicados. Aparecerán aquí después de revisarlos. <a href="reportar.html">Registra el tuyo</a>.');
        return;
      }
      filas.sort(function (a, b) { return (b.fecha + b.hora).localeCompare(a.fecha + a.hora); });
      reg.innerHTML = '<table class="stack"><thead><tr><th>Fecha</th><th>Hora</th><th>Sector</th><th>Tipo</th><th>Detonaciones (aprox.)</th><th>Efectos</th></tr></thead><tbody>' +
        filas.map(function (x) {
          return "<tr><td>" + esc(x.fecha) + "</td><td>" + esc(x.hora) + "</td><td>" + esc(x.sector) + "</td><td>" +
            esc(x.tipo) + "</td><td>" + esc(x.cantidad) + "</td><td>" + esc(x.efectos) + "</td></tr>";
        }).join("") + "</tbody></table>";
      etiquetar(reg);
      var orden = ["18","19","20","21","22","23","00","01","02","03","04","05","06","07","08","09","10","11","12","13","14","15","16","17"];
      var cubos = {};
      filas.forEach(function (x) { var h = String(x.hora || "").slice(0, 2); if (/^\d\d$/.test(h)) cubos[h] = (cubos[h] || 0) + 1; });
      var max = 1;
      Object.keys(cubos).forEach(function (k) { if (cubos[k] > max) max = cubos[k]; });
      var cont = document.getElementById("horas");
      if (cont) cont.innerHTML = orden.filter(function (h) { return cubos[h]; }).map(function (h) {
        return '<div class="bar"><span>' + h + ':00</span><span><i style="width:' + Math.round(cubos[h] / max * 100) + '%"></i></span><span>' + cubos[h] + "</span></div>";
      }).join("");
      var noche = filas.filter(function (x) { var h = parseInt(String(x.hora).slice(0, 2), 10); return h >= 22 || h < 6; }).length;
      var el = document.getElementById("noche");
      if (el) el.textContent = Math.round(noche / filas.length * 100) + " %";
    }).catch(function (e) {
      aviso(reg, e && e.message === "archivo"
        ? "El registro se carga cuando el sitio está publicado. Abierto desde el disco, el navegador no permite leer los datos."
        : "No se pudo cargar el registro en este momento.");
    });
  }

  var tra = document.getElementById("tramites");
  if (tra) {
    cargarCSV(C.tramites_csv, "datos/tramites.csv").then(function (filas) {
      if (!filas.length) { aviso(tra, "Aún no hay trámites registrados."); return; }
      tra.innerHTML = '<table class="stack"><thead><tr><th>Trámite</th><th>Institución</th><th>Presentado</th><th>Plazo</th><th>Estado</th><th>Expediente</th></tr></thead><tbody>' +
        filas.map(function (x) {
          return "<tr><td>" + esc(x.tramite) + "</td><td>" + esc(x.institucion) + "</td><td>" + esc(x.presentado || "Por presentar") +
            "</td><td>" + esc(x.plazo) + "</td><td><b>" + esc(x.estado) + "</b></td><td>" + esc(x.expediente || "—") + "</td></tr>";
        }).join("") + "</tbody></table>";
      etiquetar(tra);
    }).catch(function (e) {
      aviso(tra, e && e.message === "archivo" ? "La tabla se carga cuando el sitio está publicado." : "No se pudo cargar el estado de los trámites.");
    });
  }

  // Archivo histórico de incidentes
  var arc = document.getElementById("archivo");
  if (arc) {
    cargarCSV(C.archivo_csv, "datos/archivo.csv").then(function (filas) {
      filas = filas.filter(function (x) { return x.fecha; });
      if (!filas.length) { aviso(arc, "El archivo histórico todavía está vacío."); return; }
      filas.sort(function (a, b) { return String(b.fecha).localeCompare(String(a.fecha)); });
      var etiqueta = function (v) {
        return /^s[ií]$/i.test(v) ? '<span class="tag tV">Verificado</span>' : '<span class="tag tM">Por confirmar</span>';
      };
      arc.innerHTML = '<table class="stack"><thead><tr><th>Fecha</th><th>Lugar</th><th>Qué pasó</th><th>Fallecidos</th><th>Heridos</th><th>Fuente</th></tr></thead><tbody>' +
        filas.map(function (x) {
          var f = https(x.fuente_url) ? '<a href="' + esc(x.fuente_url) + '" rel="noopener">' + esc(x.fuente_nombre || "Fuente") + "</a>" : esc(x.fuente_nombre || "—");
          return "<tr><td>" + esc(x.fecha) + "</td><td>" + esc(x.lugar) + "</td><td>" + etiqueta(x.verificado) + " " + esc(x.tipo_evento) +
            "</td><td>" + esc(x.fallecidos || "—") + "</td><td>" + esc(x.heridos || "—") + "</td><td>" + f + "</td></tr>";
        }).join("") + "</tbody></table>";
      etiquetar(arc);
    }).catch(function (e) {
      aviso(arc, e && e.message === "archivo" ? "El archivo se carga cuando el sitio está publicado." : "No se pudo cargar el archivo histórico.");
    });
  }

  // Formulario externo (opcional)
  var sin = document.getElementById("sin-form");
  var con = document.getElementById("con-form");
  if (sin && con && https(C.formulario_url)) {
    sin.hidden = true; con.hidden = false;
    var abrir = document.getElementById("abrir-form");
    if (abrir) abrir.href = C.formulario_url;
    var marco = document.getElementById("form-marco");
    if (marco && https(C.formulario_embed)) {
      var f = document.createElement("iframe");
      f.title = "Formulario de reporte"; f.loading = "lazy"; f.src = C.formulario_embed;
      f.style.cssText = "width:100%;min-height:820px;border:0;border-radius:12px;background:var(--panel)";
      marco.appendChild(f);
    }
  }
})();
