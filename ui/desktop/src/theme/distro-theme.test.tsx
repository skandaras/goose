import { act, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { ThemeProvider, useTheme } from '../contexts/ThemeContext';
import { getResolvedTheme } from './theme-tokens';

function CurrentTheme() {
  const { resolvedThemeId, resolvedTheme } = useTheme();
  return <output>{`${resolvedThemeId} ${resolvedTheme}`}</output>;
}

describe('distro theme', () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each([
    { useSystemTheme: true, savedTheme: 'light' },
    { useSystemTheme: false, savedTheme: 'aura' },
    { useSystemTheme: false, savedTheme: null },
  ])('resolves to void whatever is saved ($savedTheme)', async ({ useSystemTheme, savedTheme }) => {
    vi.stubGlobal('matchMedia', () => ({
      matches: false,
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
    }));
    vi.mocked(window.electron.getSetting)
      .mockResolvedValueOnce(useSystemTheme)
      .mockResolvedValueOnce(savedTheme as never);

    await act(async () => {
      render(<CurrentTheme />, { wrapper: ThemeProvider });
    });

    expect(screen.getByRole('status')).toHaveTextContent('void dark');
    expect(document.documentElement.dataset.theme).toBe('void');
    expect(document.documentElement.classList.contains('dark')).toBe(true);
  });

  it('resolves to void before settings load', () => {
    localStorage.setItem('use_system_theme', 'false');
    localStorage.setItem('theme', 'light');
    expect(getResolvedTheme()).toBe('void');
  });
});
