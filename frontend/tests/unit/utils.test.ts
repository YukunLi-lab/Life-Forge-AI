/**
 * Unit tests for utility functions
 */

import { cn, formatDate, formatRelativeTime, truncate } from '@/lib/utils';

describe('Utility Functions', () => {
  describe('cn - className utility', () => {
    test('should merge class names', () => {
      const result = cn('text-red-500', 'bg-blue-500');
      expect(result).toContain('text-red-500');
      expect(result).toContain('bg-blue-500');
    });

    test('should handle undefined and false', () => {
      const result = cn('text-red-500', undefined, false, 'bg-blue-500');
      expect(result).toContain('text-red-500');
      expect(result).toContain('bg-blue-500');
    });

    test('should handle conditional classes', () => {
      const isActive = true;
      const result = cn('base-class', isActive && 'active-class');
      expect(result).toContain('base-class');
      expect(result).toContain('active-class');
    });
  });

  describe('formatDate', () => {
    test('should format date correctly', () => {
      const date = new Date('2024-03-15T00:00:00Z');
      const result = formatDate(date);
      expect(result).toMatch(/Mar/);
      expect(result).toMatch(/15/);
      expect(result).toMatch(/2024/);
    });

    test('should handle string date', () => {
      const result = formatDate('2024-03-15');
      expect(result).toMatch(/Mar/);
    });
  });

  describe('formatRelativeTime', () => {
    test('should return "just now" for recent times', () => {
      const result = formatRelativeTime(new Date());
      expect(result).toBe('just now');
    });

    test('should return minutes ago', () => {
      const past = new Date(Date.now() - 5 * 60 * 1000); // 5 minutes ago
      const result = formatRelativeTime(past);
      expect(result).toBe('5m ago');
    });

    test('should return hours ago', () => {
      const past = new Date(Date.now() - 3 * 60 * 60 * 1000); // 3 hours ago
      const result = formatRelativeTime(past);
      expect(result).toBe('3h ago');
    });

    test('should return days ago', () => {
      const past = new Date(Date.now() - 2 * 24 * 60 * 60 * 1000); // 2 days ago
      const result = formatRelativeTime(past);
      expect(result).toBe('2d ago');
    });
  });

  describe('truncate', () => {
    test('should truncate long strings', () => {
      const longString = 'a'.repeat(50);
      const result = truncate(longString, 20);
      expect(result).toHaveLength(23); // 20 + '...'
      expect(result).toEndWith('...');
    });

    test('should not truncate short strings', () => {
      const shortString = 'hello';
      const result = truncate(shortString, 20);
      expect(result).toBe('hello');
    });

    test('should handle exact length', () => {
      const exactString = 'hello';
      const result = truncate(exactString, 5);
      expect(result).toBe('hello');
    });
  });
});
