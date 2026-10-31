import {Easing, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {C} from './theme';

export type Crop = {t: number; x: number; y: number; w: number};
export type Screen = {id: string; start: number; end: number; file: string; crops: Crop[]; big?: boolean; blurs?: {x: number; y: number; w: number; h: number}[]; W?: number; H?: number; top?: number; left?: number; rot?: number; R?: number; bw?: number; marks?: {t0: number; t1: number; x: number; y: number; w: number; h: number}[]};

const cropAt = (crops: Crop[], t: number) => {
	if (crops.length === 1 || t <= crops[0].t) return crops[0];
	for (let i = 1; i < crops.length; i++) {
		if (t <= crops[i].t) {
			const a = crops[i - 1], b = crops[i];
			const k = Easing.inOut(Easing.cubic)((t - a.t) / Math.max(0.001, b.t - a.t));
			return {t, x: a.x + (b.x - a.x) * k, y: a.y + (b.y - a.y) * k, w: a.w + (b.w - a.w) * k};
		}
	}
	return crops[crops.length - 1];
};

// Chèn màn hình lên khung hình (không phải chuyển cảnh): thẻ bo góc nằm phía dưới, mặt người vẫn thấy phía trên.
export const ScreenCard: React.FC<{item: Screen}> = ({item}) => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const dur = (item.end - item.start) * fps;
	const enter = spring({frame, fps, config: {damping: 16, stiffness: 170}});
	const exit = interpolate(frame, [dur - 7, dur], [1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
	const W = item.W ?? (item.big ? 984 : 888);
	const H = (item as any).H ?? Math.round((W * 9) / 16);
	const top = item.top ?? (item.big ? 900 : 940);
	const off = (item as any)._off ?? 0;
	const cr = cropAt(item.crops, frame / fps + off);
	const s = W / cr.w;
	return (
		<div
			style={{
				position: 'absolute', left: item.left ?? (1080 - W) / 2, top, width: W, height: H, borderRadius: item.R ?? 36, overflow: 'hidden', background: '#fff',
				border: `${item.bw ?? 7}px solid ${C.white}`, boxSizing: 'content-box', marginLeft: -(item.bw ?? 7), marginTop: -(item.bw ?? 7),
				boxShadow: '0 24px 60px rgba(44,48,95,0.55)', opacity: exit * Math.min(1, enter * 1.6),
				transform: `translateY(${interpolate(enter, [0, 1], [90, 0])}px) scale(${interpolate(enter, [0, 1], [0.94, 1])}) rotate(${item.rot ?? 0}deg)`,
			}}
		>
			<OffthreadVideo
				src={staticFile(item.file)}
				muted
				trimBefore={Math.round(off * fps)}
				style={{position: 'absolute', width: 1920 * s, height: 1080 * s, left: -cr.x * s, top: -cr.y * s, maxWidth: 'none'}}
			/>
			{(item.marks ?? []).filter((m) => frame / fps + off >= m.t0 && frame / fps + off < m.t1).map((m, i) => {
				const pulse = 1 + Math.sin(frame / 4) * 0.012;
				return <div key={'m' + i} style={{position: 'absolute', left: (m.x - cr.x) * s - 8, top: (m.y - cr.y) * s - 8, width: m.w * s + 16, height: m.h * s + 16, border: '6px solid #FF2D9B', borderRadius: 18, boxShadow: '0 0 28px rgba(255,45,155,0.85)', transform: `scale(${pulse})`}} />;
			})}
			{(item.blurs ?? []).map((b, i) => (
				<div key={i} style={{position: 'absolute', left: (b.x - cr.x) * s, top: (b.y - cr.y) * s, width: b.w * s, height: b.h * s, backdropFilter: 'blur(9px)', WebkitBackdropFilter: 'blur(9px)', background: 'rgba(255,255,255,0.12)'}} />
			))}
		</div>
	);
};
