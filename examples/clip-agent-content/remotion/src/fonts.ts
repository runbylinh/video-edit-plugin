import '@fontsource/be-vietnam-pro/800-italic.css';
import '@fontsource/be-vietnam-pro/900-italic.css';
// Be Vietnam Pro đóng gói sẵn (có đủ dấu tiếng Việt, chạy không cần mạng)
import '@fontsource/be-vietnam-pro/400.css';
import '@fontsource/be-vietnam-pro/500.css';
import '@fontsource/be-vietnam-pro/600.css';
import '@fontsource/be-vietnam-pro/700.css';
import '@fontsource/be-vietnam-pro/800.css';
import '@fontsource/be-vietnam-pro/900.css';
import {continueRender, delayRender, staticFile} from 'remotion';

const loaded = new Set<string>();

// Nạp font riêng của thương hiệu (brand.font.file) nếu có
export const useBrandFont = (family: string, file: string | null) => {
	if (!file || loaded.has(file)) return;
	loaded.add(file);
	const handle = delayRender(`Nạp font ${file}`);
	const face = new FontFace(family, `url(${staticFile(file)})`);
	face
		.load()
		.then((f) => {
			document.fonts.add(f);
			continueRender(handle);
		})
		.catch((err) => {
			console.error('Không nạp được font', file, err);
			continueRender(handle);
		});
};
