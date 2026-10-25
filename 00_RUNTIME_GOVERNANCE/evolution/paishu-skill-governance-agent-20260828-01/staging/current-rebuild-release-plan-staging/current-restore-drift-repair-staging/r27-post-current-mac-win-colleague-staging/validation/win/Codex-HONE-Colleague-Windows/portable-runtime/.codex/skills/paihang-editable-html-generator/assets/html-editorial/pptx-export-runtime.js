(() => {
  'use strict';

  const API_NAME = '<UserName>_PPTX_EXPORT_V1';
  const DEFAULT_SLIDE_WIDTH_IN = 13.333;
  const DEFAULT_SLIDE_HEIGHT_IN = 7.5;
  const MAX_SLIDES = 100;
  const MAX_OBJECTS = 1000;
  const MAX_BACKGROUND_PIXELS = 16_000_000;
  const FORBIDDEN_EDITOR_TEXT = ['文字编辑', '替换素材', '导出海报', '导出 Word', '导出 MD', '下载 PDF', '导出 PPTX', '保存新版 HTML'];

  const qsa = (selector, scope = document) => Array.from(scope.querySelectorAll(selector));
  const clamp = (value, minimum, maximum) => Math.min(maximum, Math.max(minimum, value));

  function normalizeText(value) {
    return String(value || '').replace(/\s+/g, ' ').trim();
  }

  function cssColorToHex(value, fallback = '000000') {
    const text = String(value || '').trim();
    if (/^#[0-9a-f]{6}$/i.test(text)) return text.slice(1).toUpperCase();
    if (/^#[0-9a-f]{3}$/i.test(text)) return text.slice(1).split('').map((char) => char + char).join('').toUpperCase();
    const match = text.match(/rgba?\(\s*(\d+(?:\.\d+)?)\s*[, ]\s*(\d+(?:\.\d+)?)\s*[, ]\s*(\d+(?:\.\d+)?)/i);
    if (!match) return fallback;
    return match.slice(1, 4).map((part) => clamp(Math.round(Number(part)), 0, 255).toString(16).padStart(2, '0')).join('').toUpperCase();
  }

  function cssOpacityToTransparency(style) {
    const opacity = clamp(Number.parseFloat(style.opacity || '1') || 1, 0, 1);
    return Math.round((1 - opacity) * 100);
  }

  function fontFamily(style) {
    const selected = String(style.fontFamily || 'Arial').split(',')[0].replace(/["']/g, '').trim() || 'Arial';
    if (['-apple-system', 'BlinkMacSystemFont', 'system-ui', 'sans-serif'].includes(selected)) return 'Arial Unicode MS';
    if (['serif', 'Georgia', 'Times New Roman'].includes(selected)) return 'STSong';
    return selected;
  }

  function sourceSize(node) {
    const rect = node.getBoundingClientRect();
    const width = Number(node.dataset.paihangSlideWidth) || node.scrollWidth || node.clientWidth || rect.width;
    const height = Number(node.dataset.paihangSlideHeight) || node.scrollHeight || node.clientHeight || rect.height;
    if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0 || height <= 0) {
      throw new Error('PPTX 源页面尺寸不可测量；请让 slide 可见或声明 data-paihang-slide-width/height');
    }
    return { width, height, rect };
  }

  function slideNodes(scope) {
    const profile = scope.dataset.paihangPptxProfile;
    if (!['web-deck-v1', 'semantic-document-v1'].includes(profile)) {
      throw new Error('缺少受支持的 data-paihang-pptx-profile');
    }
    const explicit = qsa('[data-paihang-slide], section.slide, .slide', scope)
      .filter((node) => node.dataset.paihangPptxRole !== 'ignore');
    const unique = [...new Set(explicit)].filter((node) => !explicit.some((other) => other !== node && other.contains(node)));
    const nodes = unique.length ? unique : [scope];
    if (nodes.length > MAX_SLIDES) throw new Error(`PPTX 页数 ${nodes.length} 超过上限 ${MAX_SLIDES}`);
    return { profile, nodes };
  }

  function elementBox(element, slideNode, size, slideWidthIn, slideHeightIn) {
    const elementRect = element.getBoundingClientRect();
    const slideRect = slideNode.getBoundingClientRect();
    const originLeft = slideRect.width > 0 ? slideRect.left : 0;
    const originTop = slideRect.height > 0 ? slideRect.top : 0;
    const scaleX = slideWidthIn / size.width;
    const scaleY = slideHeightIn / size.height;
    const leftPx = elementRect.width > 0 ? elementRect.left - originLeft : element.offsetLeft;
    const topPx = elementRect.height > 0 ? elementRect.top - originTop : element.offsetTop;
    const widthPx = elementRect.width || element.offsetWidth;
    const heightPx = elementRect.height || element.offsetHeight;
    return {
      x: clamp(leftPx * scaleX, 0, slideWidthIn),
      y: clamp(topPx * scaleY, 0, slideHeightIn),
      w: clamp(widthPx * scaleX, 0.05, slideWidthIn),
      h: clamp(heightPx * scaleY, 0.05, slideHeightIn),
      scaleX,
      scaleY
    };
  }

  function prepareBackgroundClone(cloneDocument, sourceId) {
    const source = cloneDocument.querySelector(`[data-paihang-pptx-source-id="${sourceId}"]`);
    if (!source) return;
    source.querySelectorAll('[data-paihang-pptx-role="ignore"], [data-paihang-export-exclude], [data-paihang-editor-chrome]').forEach((node) => {
      node.style.visibility = 'hidden';
    });
    source.querySelectorAll('[data-paihang-editable], th, td').forEach((node) => {
      node.style.color = 'transparent';
      node.style.textShadow = 'none';
      node.style.webkitTextStrokeColor = 'transparent';
    });
    source.querySelectorAll('img, video').forEach((node) => {
      node.style.opacity = '0';
    });
  }

  async function captureDecorativeBackground(node, size) {
    if (typeof window.html2canvas !== 'function') throw new Error('html2canvas 离线依赖缺失，无法烘焙 PPTX 装饰层');
    const sourceId = `pptx-source-${crypto.randomUUID ? crypto.randomUUID() : Date.now()}`;
    const previousId = node.dataset.paihangPptxSourceId;
    node.dataset.paihangPptxSourceId = sourceId;
    const rawPixels = size.width * size.height;
    const scale = rawPixels > MAX_BACKGROUND_PIXELS ? Math.sqrt(MAX_BACKGROUND_PIXELS / rawPixels) : 1;
    try {
      const canvas = await window.html2canvas(node, {
        scale,
        useCORS: true,
        allowTaint: false,
        backgroundColor: null,
        logging: false,
        imageTimeout: 15_000,
        onclone: (cloneDocument) => prepareBackgroundClone(cloneDocument, sourceId)
      });
      return canvas.toDataURL('image/png');
    } finally {
      if (previousId) node.dataset.paihangPptxSourceId = previousId;
      else delete node.dataset.paihangPptxSourceId;
    }
  }

  function nativeTextElements(node) {
    return qsa('[data-paihang-editable]', node).filter((element) => {
      if (element.closest('[data-paihang-editor-chrome], [data-paihang-export-exclude], table')) return false;
      return element.dataset.paihangPptxRole !== 'ignore' && normalizeText(element.textContent);
    });
  }

  function addNativeText(slide, element, slideNode, size, slideWidthIn, slideHeightIn) {
    const box = elementBox(element, slideNode, size, slideWidthIn, slideHeightIn);
    const style = getComputedStyle(element);
    const fontPx = Number.parseFloat(style.fontSize) || 16;
    const pointScale = box.scaleX * 72;
    const fontPt = clamp(fontPx * pointScale, 6, 256);
    const letterSpacingPx = Number.parseFloat(style.letterSpacing);
    const lineHeightPx = Number.parseFloat(style.lineHeight);
    const options = {
      x: box.x,
      y: box.y,
      w: box.w,
      h: box.h,
      margin: 0,
      fontFace: fontFamily(style),
      fontSize: fontPt,
      lang: 'zh-CN',
      color: cssColorToHex(style.color),
      bold: Number.parseInt(style.fontWeight, 10) >= 600 || style.fontWeight === 'bold',
      italic: style.fontStyle === 'italic',
      align: ['left', 'center', 'right', 'justify'].includes(style.textAlign) ? style.textAlign : 'left',
      valign: 'top',
      fit: 'shrink',
      transparency: cssOpacityToTransparency(style),
      breakLine: false,
      isTextBox: true
    };
    if (Number.isFinite(letterSpacingPx) && Math.abs(letterSpacingPx) > 0.01) {
      const charSpacing = letterSpacingPx * pointScale;
      if (charSpacing >= 1 && charSpacing <= 256) options.charSpacing = charSpacing;
    }
    if (Number.isFinite(lineHeightPx) && lineHeightPx > 0) options.lineSpacingMultiple = clamp(lineHeightPx / fontPx, 0.5, 5);
    slide.addText(element.innerText || element.textContent || '', options);
  }

  function imageToPngData(image) {
    const canvas = document.createElement('canvas');
    const width = image.naturalWidth || image.videoWidth || 1;
    const height = image.naturalHeight || image.videoHeight || 1;
    canvas.width = width;
    canvas.height = height;
    const context = canvas.getContext('2d');
    if (!context) throw new Error('图片转换 Canvas 不可用');
    try {
      context.drawImage(image, 0, 0, width, height);
      return canvas.toDataURL('image/png');
    } catch (error) {
      throw new Error(`图片无法进入 PPTX：${error instanceof Error ? error.message : String(error)}`);
    }
  }

  function addNativeImages(slide, node, slideNode, size, slideWidthIn, slideHeightIn) {
    let count = 0;
    qsa('img', node).filter((image) => !image.closest('[data-paihang-editor-chrome], [data-paihang-export-exclude]') && image.dataset.paihangPptxRole !== 'ignore').forEach((image) => {
      if (!image.complete || !image.naturalWidth) throw new Error(`PPTX 图片尚未加载：${image.alt || 'unnamed image'}`);
      const box = elementBox(image, slideNode, size, slideWidthIn, slideHeightIn);
      slide.addImage({ data: imageToPngData(image), x: box.x, y: box.y, w: box.w, h: box.h });
      count += 1;
    });
    qsa('video', node).filter((video) => !video.closest('[data-paihang-editor-chrome], [data-paihang-export-exclude]') && video.dataset.paihangPptxRole !== 'ignore').forEach((video) => {
      if (video.poster) {
        const poster = new Image();
        poster.src = video.poster;
        if (poster.complete && poster.naturalWidth) {
          const box = elementBox(video, slideNode, size, slideWidthIn, slideHeightIn);
          slide.addImage({ data: imageToPngData(poster), x: box.x, y: box.y, w: box.w, h: box.h });
          count += 1;
        }
      }
    });
    return count;
  }

  function addNativeTables(slide, node, slideNode, size, slideWidthIn, slideHeightIn) {
    let count = 0;
    qsa('table', node).filter((table) => table.dataset.paihangPptxRole !== 'ignore').forEach((table) => {
      const rows = qsa('tr', table).map((row) => qsa('th,td', row).map((cell) => normalizeText(cell.textContent)));
      if (!rows.length || !rows.some((row) => row.length)) return;
      const box = elementBox(table, slideNode, size, slideWidthIn, slideHeightIn);
      const style = getComputedStyle(table);
      slide.addTable(rows, {
        x: box.x,
        y: box.y,
        w: box.w,
        h: box.h,
        border: { type: 'solid', color: 'CBD5E1', pt: 0.75 },
        color: cssColorToHex(style.color),
        fontFace: fontFamily(style),
        fontSize: clamp((Number.parseFloat(style.fontSize) || 14) * box.scaleX * 72, 6, 72),
        margin: 0.04,
        valign: 'mid',
        autoFit: false
      });
      count += 1;
    });
    return count;
  }

  async function validatePptx(blob, expectedSlideCount, expectedText, expectedImageCount = 0) {
    const signature = new Uint8Array(await blob.slice(0, 4).arrayBuffer());
    if (signature[0] !== 0x50 || signature[1] !== 0x4b) throw new Error('PPTX ZIP 签名无效');
    if (typeof window.JSZip !== 'function') throw new Error('JSZip 离线依赖缺失，无法检查 PPTX');
    const zip = await window.JSZip.loadAsync(blob);
    for (const required of ['[Content_Types].xml', '_rels/.rels', 'ppt/presentation.xml', 'ppt/_rels/presentation.xml.rels']) {
      if (!zip.file(required)) throw new Error(`PPTX 缺少 ${required}`);
    }
    const slideFiles = Object.keys(zip.files).filter((path) => /^ppt\/slides\/slide\d+\.xml$/.test(path)).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
    if (slideFiles.length !== expectedSlideCount) throw new Error(`PPTX 页数 ${slideFiles.length} 与预期 ${expectedSlideCount} 不一致`);
    const slideXml = (await Promise.all(slideFiles.map((path) => zip.file(path).async('string')))).join('\n');
    if (!/<a:t>/.test(slideXml)) throw new Error('PPTX 没有原生可编辑文本对象');
    const firstExpected = expectedText.find(Boolean);
    if (firstExpected && !slideXml.includes(firstExpected)) throw new Error('PPTX 原生文本未包含编辑后的 HTML 内容');
    const forbidden = FORBIDDEN_EDITOR_TEXT.filter((text) => slideXml.includes(text));
    if (forbidden.length) throw new Error(`PPTX 含编辑器文案：${forbidden.join(', ')}`);
    const mediaFiles = Object.keys(zip.files).filter((path) => /^ppt\/media\//.test(path) && !zip.files[path].dir);
    if (mediaFiles.length < expectedSlideCount + expectedImageCount) throw new Error('PPTX 原生图片层数量不足');
    return { slideCount: slideFiles.length, nativeText: true, mediaCount: mediaFiles.length };
  }

  async function build(scope, sizePlan = null) {
    if (typeof window.PptxGenJS !== 'function') throw new Error('PptxGenJS 离线依赖缺失');
    if (!scope) throw new Error('PPTX 导出根不存在');
    const { profile, nodes } = slideNodes(scope);
    const sizes = nodes.map(sourceSize);
    const firstAspect = sizes[0].width / sizes[0].height;
    if (nodes.length > 1 && sizes.some((size) => Math.abs(size.width / size.height - firstAspect) > 0.02)) {
      throw new Error('多页 HTML 的 slide 比例不一致，不能写入同一 PPTX');
    }
    const physical = sizePlan?.physical_box;
    const slideWidthIn = Number(physical?.width) > 0 && physical?.unit === 'in' ? Number(physical.width) : DEFAULT_SLIDE_WIDTH_IN;
    const slideHeightIn = Number(physical?.height) > 0 && physical?.unit === 'in' ? Number(physical.height) : DEFAULT_SLIDE_HEIGHT_IN;
    if (slideWidthIn < 1 || slideHeightIn < 1 || slideWidthIn > 56 || slideHeightIn > 56) throw new Error('PPTX profile 页面尺寸超出安全范围');
    const targetAspect = slideWidthIn / slideHeightIn;
    if (profile === 'web-deck-v1' && Math.abs(firstAspect - targetAspect) > 0.02) throw new Error(`Web Deck 源比例 ${firstAspect.toFixed(3)} 与 PPTX profile ${targetAspect.toFixed(3)} 不一致；请先按目标比例重排`);

    const presentation = new window.PptxGenJS();
    const layoutName = `<UserName>_${String(sizePlan?.profile_id || 'DECK_16_9').replace(/[^A-Za-z0-9_]/g, '_').toUpperCase()}`;
    presentation.defineLayout({ name: layoutName, width: slideWidthIn, height: slideHeightIn });
    presentation.layout = layoutName;
    presentation.author = '<UserName>';
    presentation.company = '<UserName>';
    presentation.subject = 'Editable HTML export';
    presentation.title = document.title || '<UserName> Editable HTML';
    presentation.lang = 'zh-CN';
    presentation.theme = {
      headFontFace: 'Arial Unicode MS',
      bodyFontFace: 'Arial Unicode MS',
      lang: 'zh-CN'
    };

    const expectedText = [];
    let objectCount = 0;
    let nativeImageCount = 0;
    for (let index = 0; index < nodes.length; index += 1) {
      const node = nodes[index];
      const size = sizes[index];
      const slide = presentation.addSlide();
      const background = await captureDecorativeBackground(node, size);
      slide.addImage({ data: background, x: 0, y: 0, w: slideWidthIn, h: slideHeightIn });
      objectCount += 1;
      for (const element of nativeTextElements(node)) {
        addNativeText(slide, element, node, size, slideWidthIn, slideHeightIn);
        expectedText.push(normalizeText(element.textContent));
        objectCount += 1;
      }
      const imageCount = addNativeImages(slide, node, node, size, slideWidthIn, slideHeightIn);
      nativeImageCount += imageCount;
      objectCount += imageCount;
      objectCount += addNativeTables(slide, node, node, size, slideWidthIn, slideHeightIn);
      if (objectCount > MAX_OBJECTS) throw new Error(`PPTX 对象数超过上限 ${MAX_OBJECTS}`);
    }

    const output = await presentation.write({ outputType: 'blob', compression: true });
    const blob = output instanceof Blob ? output : new Blob([output], { type: 'application/vnd.openxmlformats-officedocument.presentationml.presentation' });
    const validation = await validatePptx(blob, nodes.length, expectedText, nativeImageCount);
    return { blob, profile, sizeProfile: sizePlan?.profile_id || 'deck_16_9_landscape', slideWidthIn, slideHeightIn, slideCount: nodes.length, objectCount, nativeImageCount, validation };
  }

  window[API_NAME] = Object.freeze({ build, validatePptx });
})();
