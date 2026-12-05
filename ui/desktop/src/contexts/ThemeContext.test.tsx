import { act, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { Settings } from '../utils/settings';
import { ThemeProvider, useTheme } from './ThemeContext';

// Exercise upstream theme resolution; distro-theme.test.tsx covers the forced theme.
vi.mock('../theme/distro-theme', async (importOriginal) => ({
  ...(await importOriginal<object>()),
  DISTRO_THEME: null,
}));

function CurrentTheme() {
  const { userThemePreference, resolvedThemeId } = useTheme();
  return <output>{`${userThemePreference}: ${resolvedThemeId}`}</output>;
}

describe('ThemeProvider', () => {
  afterEach(() => vi.unstubAllGlobals());

  it.each([
    { savedTheme: null, useSystemTheme: false, expected: 'light: light' },
    { savedTheme: undefined, useSystemTheme: false, expected: 'light: light' },
    { savedTheme: 'retired-theme', useSystemTheme: false, expected: 'light: light' },
    { savedTheme: 'constructor', useSystemTheme: false, expected: 'light: light' },
    { savedTheme: 'aura', useSystemTheme: false, expected: 'aura: aura' },
    { savedTheme: null, useSystemTheme: true, expected: 'system: dark' },
  ])(
    'resolves saved theme $savedTheme with useSystemTheme=$useSystemTheme',
    async ({ savedTheme, useSystemTheme, expected }) => {
      vi.stubGlobal('matchMedia', () => ({
        matches: true,
        addEventListener: vi.fn(),
        removeEventListener: vi.fn(),
      }));
      vi.mocked(window.electron.getSetting)
        .mockResolvedValueOnce(useSystemTheme)
        .mockResolvedValueOnce(savedTheme as Settings['theme']);

      await act(async () => {
        render(<CurrentTheme />, { wrapper: ThemeProvider });
      });

      expect(screen.getByRole('status')).toHaveTextContent(expected);
    }
  );
});
