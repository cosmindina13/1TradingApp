import { LineStyle, isBusinessDay, isUTCTimestamp } from "lightweight-charts";
// ../lwc-toolkit/dist/simple-clone.js
function cloneReadonly(obj) {
	return JSON.parse(JSON.stringify(obj));
}
// ../lwc-toolkit/dist/time.js
/**
* Converts any of the library's time representations to milliseconds since the
* epoch, building business days and date strings as UTC midnight.
*
* Use this rather than {@link convertTime} whenever the result is compared with
* a `UTCTimestamp` from the chart, or formatted with the `getUTC*` date getters:
* unlike {@link convertTime} it is independent of the machine's time zone, so
* the same input always yields the same number.
*
* @param t - the time to convert.
* @returns milliseconds since the epoch.
*/
function convertTimeUTC(t) {
	if (isUTCTimestamp(t)) return t * 1e3;
	if (isBusinessDay(t)) return Date.UTC(t.year, t.month - 1, t.day);
	const [year, month, day] = t.split("-").map((part) => parseInt(part, 10));
	return Date.UTC(year, month - 1, day);
}
// ../lwc-toolkit/dist/dom/pane-element.js
/**
* Structural check instead of `instanceof HTMLElement`, so these helpers also
* work when the chart lives in another document or realm (an iframe, a popup
* window), where `HTMLElement` is a different constructor.
*/
function isHtmlElement(node) {
	return typeof node === "object" && node !== null && "style" in node && typeof node.querySelector === "function";
}
/**
* The element inside a pane which shares the coordinate space of the pane's
* canvases – the wrapper an overlay (a DOM legend, a focus ring, a tooltip)
* should be appended to so that it lines up with what is drawn.
*
* Returns `null` while the pane has no HTML element yet: a freshly created pane
* only gets one on the next redraw, so call `requestUpdate()` and retry.
*
* This depends on the DOM structure the library builds (a table row per pane,
* whose main cell is the one with `position: relative`, wrapping the canvases in
* a single child element) rather than on public API. It is deliberately the one
* place in the toolkit that knows about it: if that structure ever changes, this
* is the module to update.
*/
function paneContentElement(pane) {
	const paneElement = pane.getHTMLElement();
	if (!isHtmlElement(paneElement)) return null;
	const cells = Array.from(paneElement.children).filter(isHtmlElement);
	const paneCell = cells.find((cell) => cell.style.position === "relative" && cell.querySelector("canvas") !== null) ?? cells.find((cell) => cell.querySelector("canvas") !== null);
	if (paneCell === void 0) return null;
	return isHtmlElement(paneCell.firstElementChild) ? paneCell.firstElementChild : paneCell;
}
// ../lwc-toolkit/dist/dimensions/positions.js
function centreOffset(lineBitmapWidth) {
	return Math.floor(lineBitmapWidth * .5);
}
/**
* Calculates the bitmap position for an item with a desired length (height or width), and centred according to
* an position coordinate defined in media sizing.
* @param positionMedia - position coordinate for the bar (in media coordinates)
* @param pixelRatio - pixel ratio. Either horizontal for x positions, or vertical for y positions
* @param desiredWidthMedia - desired width (in media coordinates)
* @returns Position of of the start point and length dimension.
*/
function positionsLine(positionMedia, pixelRatio, desiredWidthMedia = 1, widthIsBitmap) {
	const scaledPosition = Math.round(pixelRatio * positionMedia);
	const lineBitmapWidth = widthIsBitmap ? desiredWidthMedia : Math.round(desiredWidthMedia * pixelRatio);
	return {
		position: scaledPosition - centreOffset(lineBitmapWidth),
		length: lineBitmapWidth
	};
}
// ../lwc-toolkit/dist/assertions.js
function ensureDefined(value) {
	if (value === void 0) throw new Error("Value is undefined");
	return value;
}
// ../lwc-toolkit/dist/plugin-base.js
var PluginBase = class {
	constructor() {
		Object.defineProperty(this, "_chart", {
			enumerable: true,
			configurable: true,
			writable: true,
			value: void 0
		});
		Object.defineProperty(this, "_series", {
			enumerable: true,
			configurable: true,
			writable: true,
			value: void 0
		});
		Object.defineProperty(this, "_requestUpdate", {
			enumerable: true,
			configurable: true,
			writable: true,
			value: void 0
		});
		Object.defineProperty(this, "_fireDataUpdated", {
			enumerable: true,
			configurable: true,
			writable: true,
			value: (scope) => {
				if (this.dataUpdated) this.dataUpdated(scope);
			}
		});
	}
	requestUpdate() {
		if (this._requestUpdate) this._requestUpdate();
	}
	attached({ chart, series, requestUpdate }) {
		this._chart = chart;
		this._series = series;
		this._series.subscribeDataChanged(this._fireDataUpdated);
		this._requestUpdate = requestUpdate;
		this.requestUpdate();
	}
	detached() {
		this._series?.unsubscribeDataChanged(this._fireDataUpdated);
		this._chart = void 0;
		this._series = void 0;
		this._requestUpdate = void 0;
	}
	get chart() {
		return ensureDefined(this._chart);
	}
	get series() {
		return ensureDefined(this._series);
	}
};
/**
* A ready-made `ISeriesPrimitiveAxisView` over an {@link AxisLabelSource}, for
* labels on the price axis or on the time axis.
*
* The source is read on every call, so there is no separate update step to keep
* in sync: a view built over a source which resolves its coordinate from the
* chart is always current. Whenever the source coordinate is `null` the view
* reports {@link OFFSCREEN_LABEL_COORDINATE} and `visible: false`, so a label
* for a time or a price which cannot be placed is never drawn at coordinate 0.
*/
var AxisLabelView = class {
	constructor(source) {
		Object.defineProperty(this, "_source", {
			enumerable: true,
			configurable: true,
			writable: true,
			value: void 0
		});
		this._source = source;
	}
	/** The source this view draws, as passed to the constructor. */
	source() {
		return this._source;
	}
	coordinate() {
		return this._source.coordinate() ?? -1e5;
	}
	text() {
		return this._source.text();
	}
	textColor() {
		return this._source.textColor();
	}
	backColor() {
		return this._source.backColor();
	}
	visible() {
		if (this._source.coordinate() === null) return false;
		return this._source.visible?.() ?? true;
	}
	tickVisible() {
		if (this._source.coordinate() === null) return false;
		return this._source.tickVisible?.() ?? true;
	}
};
// ../lwc-toolkit/dist/line-style.js
/**
* The line styles the chart itself draws, by their numeric values. The values
* match `LineStyle` in `lightweight-charts`, so an option typed with the
* library's enum can be passed straight to {@link setLineStyle}.
*/
var LineStyle$1 = {
	/** A solid line. */
	Solid: 0,
	/** A dotted line. */
	Dotted: 1,
	/** A dashed line. */
	Dashed: 2,
	/** A dashed line with bigger dashes. */
	LargeDashed: 3,
	/** A dotted line with more space between dots. */
	SparseDotted: 4
};
/**
* The dash pattern the chart uses for a line style, as multiples of
* `lineWidth`: the array to hand to `CanvasRenderingContext2D.setLineDash`.
* An unknown style, and `Solid`, give an empty pattern (a solid line).
*
* @param style - line style to draw
* @param lineWidth - width of the line, in the units of the coordinate space being drawn in
*/
function getDashPattern(style, lineWidth) {
	switch (style) {
		case LineStyle$1.Solid: return [];
		case LineStyle$1.Dotted: return [lineWidth, lineWidth];
		case LineStyle$1.Dashed: return [2 * lineWidth, 2 * lineWidth];
		case LineStyle$1.LargeDashed: return [6 * lineWidth, 6 * lineWidth];
		case LineStyle$1.SparseDotted: return [lineWidth, 4 * lineWidth];
		default: return [];
	}
}
/**
* Applies a line style to a canvas context, the way the chart's own lines are
* dashed. Set `ctx.lineWidth` first: the dash lengths are multiples of it.
*
* `pixelRatio` scales the pattern for the coordinate space being drawn in. Its
* default of `1` is right whenever `ctx.lineWidth` is already in the units of
* that space — including the usual bitmap-space renderer, which sets
* `ctx.lineWidth = width * verticalPixelRatio`. Pass the pixel ratio only when
* drawing in bitmap coordinates with `ctx.lineWidth` left in media units.
*
* @returns the dash pattern which was applied
*/
function setLineStyle(ctx, style, pixelRatio = 1) {
	const dashPattern = getDashPattern(style, ctx.lineWidth * pixelRatio);
	ctx.setLineDash(dashPattern);
	return dashPattern;
}
// ../lwc-toolkit/dist/delegate.js
var Delegate = class {
	constructor() {
		Object.defineProperty(this, "_listeners", {
			enumerable: true,
			configurable: true,
			writable: true,
			value: []
		});
	}
	subscribe(callback, linkedObject, singleshot) {
		const listener = {
			callback,
			linkedObject,
			singleshot: singleshot === true
		};
		this._listeners.push(listener);
	}
	unsubscribe(callback) {
		const index = this._listeners.findIndex((listener) => callback === listener.callback);
		if (index > -1) this._listeners.splice(index, 1);
	}
	unsubscribeAll(linkedObject) {
		this._listeners = this._listeners.filter((listener) => listener.linkedObject !== linkedObject);
	}
	fire(param1) {
		const listenersSnapshot = [...this._listeners];
		this._listeners = this._listeners.filter((listener) => !listener.singleshot);
		listenersSnapshot.forEach((listener) => listener.callback(param1));
	}
	hasListeners() {
		return this._listeners.length > 0;
	}
	destroy() {
		this._listeners = [];
	}
};
// src/options.ts
/** Values used for any option not passed to the constructor. */
var defaultOptions = {
	color: "green",
	width: 3,
	lineStyle: LineStyle.Solid,
	lineVisible: true,
	showLabel: false,
	tickVisible: true,
	labelText: "",
	labelBackgroundColor: "green",
	labelTextColor: "white",
	zOrder: "normal",
	snap: "exact",
	draggable: false,
	hitTestTolerance: 4,
	id: "vertical-line"
};
/** Values used for any badge option left out. */
var defaultBadgeOptions = {
	text: "",
	color: "white",
	backgroundColor: "green",
	borderWidth: 0,
	borderRadius: 4,
	font: "12px -apple-system, BlinkMacSystemFont, \"Trebuchet MS\", Roboto, Ubuntu, sans-serif",
	padding: 4,
	margin: 4,
	verticalAlign: "top",
	horizontalAlign: "right"
};
// ../lwc-toolkit/dist/canvas/round-rect.js
function changeBorderRadius(borderRadius, offset) {
	return borderRadius.map((x) => Math.max(0, x + offset));
}
/**
* Starts a new path on the context and adds a rounded rectangle to it. The path is
* left unfilled and unstroked so that the caller can decide how to paint it.
*
* @param ctx - the canvas context to draw on.
* @param x - left edge of the rectangle.
* @param y - top edge of the rectangle.
* @param w - width of the rectangle.
* @param h - height of the rectangle.
* @param radii - corner radii, see {@link CornerRadii}. Use
* {@link clampCornerRadius} if the radius may be larger than the rectangle.
*/
function drawRoundRect(ctx, x, y, w, h, radii) {
	ctx.beginPath();
	ctx.roundRect(x, y, w, h, radii);
}
/**
* Fills a rounded rect, and strokes a border inside it when one is requested.
*
* The border is drawn centred on a path inset by half its width, so that the
* outer edge of the stroke lines up with the requested rectangle. This assumes
* both colours are opaque: with a translucent background the inset fill and the
* stroke overlap and the seam becomes visible.
*
* The border is skipped entirely - and the full rectangle simply filled - when
* `borderWidth` is 0, when `borderColor` is undefined, or when the border colour
* matches the background (in which case there is nothing to see but a seam).
*
* @param ctx - the canvas context to draw on.
* @param left - left edge of the rectangle.
* @param top - top edge of the rectangle.
* @param width - width of the rectangle.
* @param height - height of the rectangle.
* @param backgroundColor - fill colour.
* @param borderWidth - width of the border, 0 for no border.
* @param outerBorderRadius - corner radii measured on the outer edge of the border.
* @param borderColor - border colour, undefined for no border.
*/
function drawRoundRectWithBorder(ctx, left, top, width, height, backgroundColor, borderWidth = 0, outerBorderRadius = [
	0,
	0,
	0,
	0
], borderColor) {
	if (width === 0 || height === 0) return;
	borderWidth = Math.min(Math.max(0, borderWidth), Math.abs(width), Math.abs(height));
	ctx.save();
	if (borderWidth === 0 || borderColor === void 0 || borderColor === backgroundColor) {
		drawRoundRect(ctx, left, top, width, height, outerBorderRadius);
		ctx.fillStyle = backgroundColor;
		ctx.fill();
		ctx.restore();
		return;
	}
	const halfBorderWidth = borderWidth / 2;
	const radii = changeBorderRadius(outerBorderRadius, -halfBorderWidth);
	drawRoundRect(ctx, left + halfBorderWidth, top + halfBorderWidth, width - borderWidth, height - borderWidth, radii);
	ctx.fillStyle = backgroundColor;
	ctx.fill();
	ctx.lineWidth = borderWidth;
	ctx.strokeStyle = borderColor;
	ctx.stroke();
	ctx.restore();
}
// src/text-badge.ts
/**
* Draws a text badge next to a vertical line, in media (CSS pixel) coordinates.
*
* The badge is kept inside the pane: it flips to the other side of the line and
* is nudged away from the top and bottom edges rather than being clipped.
*
* @param ctx - the canvas context to draw on.
* @param x - horizontal position of the line.
* @param paneWidth - width of the pane.
* @param paneHeight - height of the pane.
* @param options - fully resolved badge options.
*/
function drawTextBadge(ctx, x, paneWidth, paneHeight, options) {
	if (options.text === "") return;
	ctx.save();
	ctx.font = options.font;
	ctx.textAlign = "left";
	ctx.textBaseline = "middle";
	const metrics = ctx.measureText(options.text);
	const textHeight = metrics.actualBoundingBoxAscent + metrics.actualBoundingBoxDescent;
	const width = metrics.width + options.padding * 2;
	const height = textHeight + options.padding * 2;
	let left = options.horizontalAlign === "right" ? x + options.margin : x - options.margin - width;
	if (left + width > paneWidth) left = x - options.margin - width;
	if (left < 0) left = Math.min(x + options.margin, Math.max(0, paneWidth - width));
	let top;
	switch (options.verticalAlign) {
		case "top":
			top = options.margin;
			break;
		case "bottom":
			top = paneHeight - options.margin - height;
			break;
		default: top = (paneHeight - height) / 2;
	}
	top = Math.max(0, Math.min(paneHeight - height, top));
	const radius = Math.min(options.borderRadius, width / 2, height / 2);
	drawRoundRectWithBorder(ctx, left, top, width, height, options.backgroundColor, options.borderWidth, [
		radius,
		radius,
		radius,
		radius
	], options.borderColor);
	ctx.fillStyle = options.color;
	ctx.fillText(options.text, left + options.padding, top + height / 2);
	ctx.restore();
}
// src/vertical-line.ts
/** Only one line may suspend a chart's controls for a pointer gesture. */
var dragOwners = /* @__PURE__ */ new WeakMap();
var VerticalLinePaneRenderer = class {
	_source;
	constructor(source) {
		this._source = source;
	}
	draw(target) {
		const x = this._source.coordinate();
		if (x === null) return;
		const options = this._source.options();
		if (options.lineVisible) target.useBitmapCoordinateSpace((scope) => {
			const ctx = scope.context;
			const position = positionsLine(x, scope.horizontalPixelRatio, options.width);
			ctx.save();
			ctx.strokeStyle = options.color;
			ctx.lineWidth = position.length;
			setLineStyle(ctx, options.lineStyle);
			const centre = position.position + position.length / 2;
			ctx.beginPath();
			ctx.moveTo(centre, 0);
			ctx.lineTo(centre, scope.bitmapSize.height);
			ctx.stroke();
			ctx.restore();
		});
		const badge = this._source.badgeOptions();
		if (badge !== null) target.useMediaCoordinateSpace((scope) => {
			drawTextBadge(scope.context, x, scope.mediaSize.width, scope.mediaSize.height, badge);
		});
	}
};
var VerticalLinePaneView = class {
	_source;
	_renderer;
	constructor(source) {
		this._source = source;
		this._renderer = new VerticalLinePaneRenderer(source);
	}
	zOrder() {
		return this._source.options().zOrder;
	}
	renderer() {
		return this._renderer;
	}
};
function isChartApi(value) {
	return typeof value === "object" && value !== null && typeof value.timeScale === "function";
}
var VerticalLine = class extends PluginBase {
	_paneViews;
	_timeAxisViews;
	_timeChanged = new Delegate();
	_options;
	_time;
	_x = null;
	_dragging = false;
	_pointerId = null;
	_restoreHandlers = null;
	_unsubscribers = [];
	constructor(...args) {
		super();
		const legacyForm = args.length > 2 || isChartApi(args[0]);
		this._time = legacyForm ? args[2] : args[0];
		const options = legacyForm ? args[3] : args[1];
		this._options = {
			...defaultOptions,
			...options
		};
		this._paneViews = [new VerticalLinePaneView(this)];
		this._timeAxisViews = [new AxisLabelView({
			coordinate: () => this._x,
			text: () => this._labelText(),
			textColor: () => this._options.labelTextColor,
			backColor: () => this._options.labelBackgroundColor,
			visible: () => this._options.showLabel,
			tickVisible: () => this._options.tickVisible
		})];
	}
	attached(param) {
		super.attached(param);
		this._updateCoordinate();
		this._subscribeDragHandlers();
	}
	detached() {
		this._endDrag();
		this._unsubscribeDragHandlers();
		super.detached();
	}
	/** The time the line is drawn at. */
	time() {
		return this._time;
	}
	/** Moves the line to another time. */
	setTime(time) {
		if (time === this._time) return;
		this._time = time;
		this._updateCoordinate();
		this.requestUpdate();
		this._timeChanged.fire(time);
	}
	/** Fired whenever the line's time changes, including while it is dragged. */
	timeChanged() {
		return this._timeChanged;
	}
	/** The line's current options. */
	options() {
		return this._options;
	}
	/** Merges `options` into the line's options and redraws it. */
	applyOptions(options) {
		const wasDraggable = this._options.draggable;
		this._options = {
			...this._options,
			...options
		};
		if (this._options.draggable !== wasDraggable) {
			this._unsubscribeDragHandlers();
			this._subscribeDragHandlers();
		}
		this._updateCoordinate();
		this.requestUpdate();
	}
	/** Horizontal position of the line, or `null` when its time is off scale. */
	coordinate() {
		return this._x;
	}
	/** Badge options with the defaults filled in, or `null` for no badge. */
	badgeOptions() {
		const badge = this._options.badge;
		if (badge === void 0 || badge.text === "") return null;
		return {
			...defaultBadgeOptions,
			...badge
		};
	}
	updateAllViews() {
		this._updateCoordinate();
	}
	timeAxisViews() {
		return this._timeAxisViews;
	}
	paneViews() {
		return this._paneViews;
	}
	hitTest(x, _y) {
		if (this._x === null || !this._options.lineVisible) return null;
		const halfWidth = this._options.width / 2;
		if (Math.abs(x - this._x) > halfWidth + this._options.hitTestTolerance) return null;
		return {
			externalId: this._options.id,
			zOrder: this._options.zOrder,
			cursorStyle: this._options.draggable ? "ew-resize" : void 0
		};
	}
	_labelText() {
		if (this._options.labelText !== "") return this._options.labelText;
		if (this._options.labelFormatter !== void 0) return this._options.labelFormatter(this._time);
		return this._defaultLabelText();
	}
	_defaultLabelText() {
		const behaviour = this.chart.horzBehaviour();
		return behaviour.formatHorzItem(behaviour.convertHorzItemToInternal(this._time));
	}
	_updateCoordinate() {
		const timeScale = this._chartOrNull()?.timeScale();
		if (timeScale === void 0) {
			this._x = null;
			return;
		}
		if (this._options.snap === "exact") {
			this._x = timeScale.timeToCoordinate(this._time);
			return;
		}
		let index = timeScale.timeToIndex(this._time, true);
		if (index !== null && index > 0) {
			const leftX = timeScale.logicalToCoordinate(index - 1);
			const rightX = timeScale.logicalToCoordinate(index);
			const left = leftX === null ? null : timeScale.coordinateToTime(leftX);
			const right = rightX === null ? null : timeScale.coordinateToTime(rightX);
			if (left !== null && right !== null) {
				const time = convertTimeUTC(this._time);
				if (Math.abs(time - convertTimeUTC(left)) < Math.abs(convertTimeUTC(right) - time)) index = index - 1;
			}
		}
		this._x = index === null ? null : timeScale.logicalToCoordinate(index);
	}
	_chartOrNull() {
		try {
			return this.chart;
		} catch {
			return null;
		}
	}
	_subscribeDragHandlers() {
		const chart = this._chartOrNull();
		if (chart === null || !this._options.draggable) return;
		const element = chart.chartElement();
		const add = (type, handler) => {
			element.addEventListener(type, handler);
			this._unsubscribers.push(() => element.removeEventListener(type, handler));
		};
		add("pointerdown", this._onPointerDown);
		add("pointermove", this._onPointerMove);
		add("pointerup", this._onPointerUp);
		add("pointercancel", this._onPointerUp);
		add("pointerleave", this._onPointerUp);
	}
	_unsubscribeDragHandlers() {
		this._endDrag();
		this._unsubscribers.forEach((unsubscribe) => unsubscribe());
		this._unsubscribers = [];
	}
	_paneX(clientX) {
		const chart = this._chartOrNull();
		if (chart === null) return null;
		const x = clientX - chart.chartElement().getBoundingClientRect().left - chart.priceScale("left").width();
		if (x < 0 || x > chart.timeScale().width()) return null;
		return x;
	}
	_onPointerDown = (event) => {
		if (this._x === null || this._dragging || !event.isPrimary || event.button !== 0) return;
		if (dragOwners.has(this.chart)) return;
		const element = paneContentElement(this.series.getPane());
		if (element === null) return;
		const box = element.getBoundingClientRect();
		if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) return;
		const x = this._paneX(event.clientX);
		const halfWidth = this._options.width / 2;
		if (x === null || Math.abs(x - this._x) > halfWidth + this._options.hitTestTolerance) return;
		this._dragging = true;
		this._pointerId = event.pointerId;
		const chart = this.chart;
		dragOwners.set(chart, this);
		const { handleScroll: scroll, handleScale: scale } = chart.options();
		const handleScroll = typeof scroll === "boolean" ? scroll : cloneReadonly(scroll);
		const handleScale = typeof scale === "boolean" ? scale : cloneReadonly(scale);
		chart.applyOptions({
			handleScroll: false,
			handleScale: false
		});
		this._restoreHandlers = () => chart.applyOptions({
			handleScroll,
			handleScale
		});
	};
	_onPointerMove = (event) => {
		if (!this._dragging || event.pointerId !== this._pointerId) return;
		const x = this._paneX(event.clientX);
		if (x === null) return;
		const time = this.chart.timeScale().coordinateToTime(x);
		if (time !== null) this.setTime(time);
	};
	_onPointerUp = (event) => {
		if (event.pointerId === this._pointerId) this._endDrag();
	};
	_endDrag() {
		this._dragging = false;
		this._pointerId = null;
		const chart = this._chartOrNull();
		if (chart !== null && dragOwners.get(chart) === this) dragOwners.delete(chart);
		if (this._restoreHandlers !== null) {
			const restore = this._restoreHandlers;
			this._restoreHandlers = null;
			restore();
		}
	}
};
/** @deprecated Use VerticalLine. */
var VertLine = VerticalLine;
export { VertLine, VerticalLine, defaultBadgeOptions, defaultOptions };
