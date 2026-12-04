import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { Modal } from 'antd';
import CustomRamp from '../components/stylesBatch/CustomRamp';

describe('CustomRamp', () => {
    it('acepta un hex escrito a mano dentro de un modal', async () => {
        const onPick = vi.fn();
        render(
            <Modal open footer={null}>
                <CustomRamp initial={['#CCCCCC']} onPick={onPick} />
            </Modal>,
        );
        fireEvent.click(screen.getByLabelText('Color 1'));
        const input = (await screen.findAllByRole('textbox')).find((el) => /^#?cccccc$/i.test(el.value));
        expect(input.closest('.ant-modal')).not.toBeNull();
        fireEvent.change(input, { target: { value: '12AB34' } });
        fireEvent.click(screen.getByRole('button', { name: 'Usar estos colores' }));
        expect(onPick).toHaveBeenCalledWith({ colores_propios: '#12AB34' });
    });
});
