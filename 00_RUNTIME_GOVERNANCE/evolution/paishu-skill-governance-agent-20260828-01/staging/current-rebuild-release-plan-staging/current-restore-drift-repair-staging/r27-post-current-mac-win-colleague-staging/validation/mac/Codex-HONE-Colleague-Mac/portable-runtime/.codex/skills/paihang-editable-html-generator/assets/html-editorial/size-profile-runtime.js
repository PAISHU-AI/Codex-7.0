((root) => {
  'use strict';

  const API_NAME = '<UserName>_SIZE_ROUTER_V1';
  const REQUEST_SCHEMA = 'paihang-size-route-request-v1';
  const RESULT_SCHEMA = 'paihang-size-route-result-v1';
  const CARRIERS = new Set(['pdf', 'docx', 'print_html', 'pptx', 'web_deck', 'png', 'ui', 'html']);
  const ORIENTATIONS = new Set(['auto', 'portrait', 'landscape']);
  const INTENTS = new Set(['prose', 'report', 'article', 'contract', 'manual', 'wide_table', 'dashboard', 'gantt', 'wide_process', 'comparison', 'presentation', 'training', 'pitch', 'mobile_story', 'vertical_presentation', 'vertical_display', 'social_card', 'square_card', 'feed', 'knowledge_card', 'editorial_card', 'banner', 'web_hero', 'print_poster', 'print_poster_landscape', 'responsive_app', 'ui', 'html', 'longform']);

  function clone(value) {
    return JSON.parse(JSON.stringify(value));
  }

  function requireCondition(condition, message) {
    if (!condition) throw new Error(message);
  }

  function indexRegistry(registry) {
    requireCondition(registry?.schema_version === 'paihang-editable-html-generator/size-profile-registry-v1', '尺寸注册表 schema 无效');
    requireCondition(Array.isArray(registry.profiles) && registry.profiles.length > 0, '尺寸注册表没有 profiles');
    const profiles = new Map();
    for (const profile of registry.profiles) {
      requireCondition(typeof profile.id === 'string' && profile.id, '尺寸 profile 缺少 id');
      requireCondition(!profiles.has(profile.id), `尺寸 profile 重复：${profile.id}`);
      profiles.set(profile.id, profile);
    }
    return profiles;
  }

  function normalizeRequest(value = {}) {
    const request = {
      schema: value.schema || REQUEST_SCHEMA,
      carrier: value.carrier || null,
      intent: value.intent || 'report',
      orientation: value.orientation || 'auto',
      size_profile: value.size_profile || 'auto',
      carrier_profiles: value.carrier_profiles && typeof value.carrier_profiles === 'object' ? { ...value.carrier_profiles } : {},
      target_platform: value.target_platform || null,
      content_metrics: value.content_metrics && typeof value.content_metrics === 'object' ? { ...value.content_metrics } : {},
      overrides: value.overrides && typeof value.overrides === 'object' ? { ...value.overrides } : {}
    };
    requireCondition(request.schema === REQUEST_SCHEMA, '尺寸请求 schema 无效');
    if (request.carrier !== null) requireCondition(CARRIERS.has(request.carrier), `不支持的请求载体：${request.carrier}`);
    requireCondition(ORIENTATIONS.has(request.orientation), `不支持的方向：${request.orientation}`);
    requireCondition(INTENTS.has(request.intent), `不支持的内容意图：${request.intent}`);
    if ((request.overrides.width !== undefined && request.overrides.width !== null) || (request.overrides.height !== undefined && request.overrides.height !== null)) requireCondition(request.carrier, '显式宽高必须同时声明 carrier');
    return request;
  }

  function carrierGroup(carrier) {
    if (['pdf', 'docx', 'print_html'].includes(carrier)) return 'print';
    if (['pptx', 'web_deck'].includes(carrier)) return 'deck';
    return carrier;
  }

  function compatible(profile, carrier) {
    const group = carrierGroup(carrier);
    if (group === 'html') return profile.carrier_group === 'html';
    if (group === 'ui') return profile.carrier_group === 'ui' || profile.carrier_group === 'viewport';
    return profile.carrier_group === group;
  }

  function automaticProfileId(request, carrier) {
    const orientation = request.orientation;
    const intent = request.intent;
    const metrics = request.content_metrics || {};
    const inferredWide = ['wide_table', 'dashboard', 'gantt', 'wide_process', 'comparison'].includes(intent)
      || Number(metrics.table_max_columns || 0) >= 6
      || Number(metrics.minimum_content_width_css_px || 0) > 900
      || Number(metrics.chart_aspect_ratio || 0) >= 1.65;

    if (['pdf', 'docx', 'print_html'].includes(carrier)) {
      return orientation === 'landscape' || (orientation === 'auto' && inferredWide) ? 'print_a4_landscape' : 'print_a4_portrait';
    }
    if (['pptx', 'web_deck'].includes(carrier)) {
      const portraitIntent = ['mobile_story', 'vertical_presentation', 'vertical_display'].includes(intent);
      return orientation === 'portrait' || (orientation === 'auto' && portraitIntent) ? 'deck_9_16_portrait' : 'deck_16_9_landscape';
    }
    if (carrier === 'png') {
      const map = {
        social_card: 'png_square', square_card: 'png_square', feed: 'png_feed_portrait',
        knowledge_card: 'png_editorial_portrait', editorial_card: 'png_editorial_portrait',
        mobile_story: 'png_story_portrait', vertical_presentation: 'png_story_portrait',
        presentation: 'png_landscape_hd', training: 'png_landscape_hd', pitch: 'png_landscape_hd',
        banner: 'png_banner_wide', web_hero: 'png_banner_wide',
        print_poster: orientation === 'landscape' ? 'png_a4_300dpi_landscape' : 'png_a4_300dpi_portrait',
        print_poster_landscape: 'png_a4_300dpi_landscape'
      };
      if (map[intent]) return map[intent];
      if (orientation === 'landscape') return 'png_landscape_hd';
      if (orientation === 'portrait' && !['prose', 'report', 'article', 'longform'].includes(intent)) return 'png_editorial_portrait';
      return 'png_longform';
    }
    if (carrier === 'html') {
      if (orientation === 'portrait') return 'html_document_portrait';
      if (orientation === 'landscape') return 'html_document_landscape';
      return 'html_responsive';
    }
    if (carrier === 'ui') return 'ui_responsive';
    throw new Error(`无法为载体选择尺寸：${carrier}`);
  }

  function selection(request, carrier, registry, profiles) {
    const carrierProfile = request.carrier_profiles?.[carrier];
    const explicitProfile = carrierProfile || (request.size_profile !== 'auto' ? request.size_profile : null);
    if (explicitProfile) {
      const profile = profiles.get(explicitProfile);
      requireCondition(profile, `尺寸 profile 不存在：${explicitProfile}`);
      if (carrierProfile) {
        requireCondition(compatible(profile, carrier), `尺寸 profile ${explicitProfile} 不适用于 ${carrier}`);
        return { profile, basis: 'explicit_carrier_profile' };
      }
      if (compatible(profile, carrier)) return { profile, basis: 'explicit_profile' };
    }
    const profileId = automaticProfileId(request, carrier);
    const profile = profiles.get(profileId);
    requireCondition(profile, `自动尺寸 profile 不存在：${profileId}`);
    const basis = request.orientation !== 'auto' ? 'explicit_orientation' : (request.intent ? `intent:${request.intent}` : 'system_default');
    return { profile, basis };
  }

  function toInches(value, unit, units) {
    if (unit === 'in') return value;
    if (unit === 'mm') return value / units.mm_per_inch;
    if (unit === 'pt') return value / units.points_per_inch;
    if (unit === 'px' || unit === 'css_px') return value / units.css_pixels_per_inch;
    throw new Error(`无法转换尺寸单位：${unit}`);
  }

  function convertPhysicalBox(box, unit, registry) {
    requireCondition(box && Number.isFinite(Number(box.width)) && Number.isFinite(Number(box.height)), '物理尺寸无效');
    const widthIn = toInches(Number(box.width), box.unit, registry.units);
    const heightIn = toInches(Number(box.height), box.unit, registry.units);
    if (unit === 'in') return { width: widthIn, height: heightIn, unit };
    if (unit === 'mm') return { width: widthIn * registry.units.mm_per_inch, height: heightIn * registry.units.mm_per_inch, unit };
    if (unit === 'pt') return { width: widthIn * registry.units.points_per_inch, height: heightIn * registry.units.points_per_inch, unit };
    if (unit === 'twip') return { width: Math.round(widthIn * registry.units.twips_per_inch), height: Math.round(heightIn * registry.units.twips_per_inch), unit };
    throw new Error(`不支持的目标单位：${unit}`);
  }

  function normalizeSafeArea(safeArea, targetUnit, registry) {
    if (!safeArea) return null;
    if (safeArea.unit === targetUnit || safeArea.unit === 'percent') return clone(safeArea);
    const converted = {};
    for (const side of ['top', 'right', 'bottom', 'left']) {
      const inches = toInches(Number(safeArea[side]), safeArea.unit, registry.units);
      converted[side] = targetUnit === 'mm' ? inches * registry.units.mm_per_inch : targetUnit === 'in' ? inches : targetUnit === 'twip' ? Math.round(inches * registry.units.twips_per_inch) : inches * registry.units.css_pixels_per_inch;
    }
    converted.unit = targetUnit;
    return converted;
  }

  function customProfile(request, carrier, registry) {
    if (request.carrier && request.carrier !== carrier) return null;
    const overrides = request.overrides || {};
    const width = Number(overrides.width);
    const height = Number(overrides.height);
    if (!Number.isFinite(width) || !Number.isFinite(height) || width <= 0 || height <= 0) return null;
    const unit = overrides.unit || (carrier === 'png' ? 'px' : ['pptx', 'web_deck'].includes(carrier) ? 'in' : ['ui', 'html'].includes(carrier) ? 'css_px' : 'mm');
    const profile = { id: `custom_${carrier}_${width}x${height}_${unit}`, carrier_group: carrierGroup(carrier), orientation: width === height ? 'square' : width > height ? 'landscape' : 'portrait', fit_mode: overrides.fit_mode || (['pdf', 'docx', 'print_html'].includes(carrier) ? 'paginate' : 'reflow') };
    if (carrier === 'png') profile.pixel_export = { width: Math.round(width), height: Math.round(height), unit: 'px', ...(overrides.dpi ? { dpi: Number(overrides.dpi) } : {}) };
    else if (['ui', 'html'].includes(carrier)) profile.logical_canvas = { width, height, unit: 'css_px' };
    else {
      profile.physical_box = { width, height, unit };
      if (['pptx', 'web_deck'].includes(carrier)) profile.logical_canvas = { width: Math.round(toInches(width, unit, registry.units) * registry.units.css_pixels_per_inch), height: Math.round(toInches(height, unit, registry.units) * registry.units.css_pixels_per_inch), unit: 'css_px' };
      if (carrier === 'docx') {
        const twips = convertPhysicalBox(profile.physical_box, 'twip', registry);
        profile.docx_page = { width_twips: twips.width, height_twips: twips.height, ...(profile.orientation === 'landscape' ? { orient: 'landscape' } : {}) };
      }
    }
    if (overrides.margins && typeof overrides.margins === 'object') profile.safe_area = { ...overrides.margins, unit: overrides.margins.unit || unit };
    return profile;
  }

  function resolve(requestValue, carrier, registry) {
    requireCondition(CARRIERS.has(carrier), `不支持的尺寸载体：${carrier}`);
    const request = normalizeRequest(requestValue);
    const profiles = indexRegistry(registry);
    const custom = customProfile(request, carrier, registry);
    const selected = custom ? { profile: custom, basis: 'explicit_dimensions' } : selection(request, carrier, registry, profiles);
    const profile = clone(selected.profile);
    const warnings = [];
    if (profile.platform_stability) warnings.push(profile.platform_stability);
    if (request.target_platform && !profile.platform_stability) warnings.push('target_platform_requires_current_spec_verification');
    if (request.orientation !== 'auto' && profile.orientation !== request.orientation && profile.orientation !== 'responsive') warnings.push('selected_profile_orientation_overrides_request');
    return {
      schema: RESULT_SCHEMA,
      profile_id: profile.id,
      carrier,
      orientation: profile.orientation,
      selection_basis: selected.basis,
      physical_box: profile.physical_box || null,
      logical_canvas: profile.logical_canvas || null,
      pixel_export: profile.pixel_export || null,
      docx_page: profile.docx_page || null,
      safe_area: profile.safe_area || null,
      fit_mode: request.overrides?.fit_mode || profile.fit_mode || 'reflow',
      qa_viewports: profile.qa_viewports || [],
      warnings,
      requires_user_confirmation: warnings.includes('target_platform_requires_current_spec_verification') || warnings.includes('reverify_before_platform_publication')
    };
  }

  function readEmbeddedJson(selector, documentRef = root.document) {
    const node = documentRef?.querySelector(selector);
    if (!node) throw new Error(`缺少内嵌尺寸配置：${selector}`);
    return JSON.parse(node.textContent || '{}');
  }

  function resolveEmbedded(carrier, documentRef = root.document) {
    const request = readEmbeddedJson('[data-paihang-size-request]', documentRef);
    const registry = readEmbeddedJson('[data-paihang-size-registry]', documentRef);
    return resolve(request, carrier, registry);
  }

  function persistPlan(plan, documentRef = root.document) {
    const node = documentRef?.querySelector('[data-paihang-size-plan]');
    if (!node) throw new Error('缺少 data-paihang-size-plan');
    let planSet = { schema: 'paihang-size-plan-set-v1', current_carrier: plan.carrier, plans: {} };
    try {
      const current = JSON.parse(node.textContent || '{}');
      if (current?.schema === 'paihang-size-plan-set-v1' && current.plans && typeof current.plans === 'object') planSet = current;
    } catch (_) {}
    planSet.current_carrier = plan.carrier;
    planSet.plans[plan.carrier] = plan;
    node.textContent = JSON.stringify(planSet);
    const exportRoot = documentRef.querySelector('[data-paihang-export-root]');
    if (exportRoot) {
      exportRoot.dataset.paihangSizeProfile = plan.profile_id;
      exportRoot.dataset.paihangOrientation = plan.orientation;
      if (plan.logical_canvas && Number.isFinite(Number(plan.logical_canvas.width)) && Number.isFinite(Number(plan.logical_canvas.height))) {
        exportRoot.style.setProperty('--paihang-logical-width', `${plan.logical_canvas.width}px`);
        exportRoot.style.setProperty('--paihang-logical-height', `${plan.logical_canvas.height}px`);
        exportRoot.style.setProperty('--paihang-logical-aspect', `${plan.logical_canvas.width} / ${plan.logical_canvas.height}`);
      }
    }
    return plan;
  }

  root[API_NAME] = Object.freeze({ normalizeRequest, resolve, resolveEmbedded, persistPlan, convertPhysicalBox, normalizeSafeArea, indexRegistry });
})(typeof window !== 'undefined' ? window : globalThis);
