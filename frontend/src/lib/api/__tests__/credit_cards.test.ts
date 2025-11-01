/**
 * Testes para API de cartões de crédito.
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import {
  getCreditCards,
  getCreditCard,
  createCreditCard,
  updateCreditCard,
  deleteCreditCard,
  getAvailableCredit,
} from '../credit_cards';
import { apiClient } from '../client';
import type { CreditCard } from '../../../types';

// Mock do apiClient
vi.mock('../client', () => ({
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
    put: vi.fn(),
    delete: vi.fn(),
  },
}));

const mockApiClient = apiClient as any;

describe('Credit Cards API', () => {
  const mockCreditCard: CreditCard = {
    id: '123e4567-e89b-12d3-a456-426614174000',
    user_id: 'user-123',
    name: 'Test Card',
    brand: 'visa',
    last_four_digits: '1234',
    expiration_month: 12,
    expiration_year: 2025,
    credit_limit: 5000,
    current_balance: 1000,
    due_day: 15,
    is_active: true,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-01T00:00:00Z',
  };

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe('getCreditCards', () => {
    it('deve buscar todos os cartões de crédito', async () => {
      const mockCards = [mockCreditCard];
      mockApiClient.get.mockResolvedValue({ data: mockCards });

      const result = await getCreditCards();

      expect(mockApiClient.get).toHaveBeenCalledWith('/credit-cards');
      expect(result).toEqual(mockCards);
    });

    it('deve retornar array vazio quando não houver cartões', async () => {
      mockApiClient.get.mockResolvedValue({ data: [] });

      const result = await getCreditCards();

      expect(result).toEqual([]);
    });
  });

  describe('getCreditCard', () => {
    it('deve buscar um cartão específico por ID', async () => {
      const cardId = '123e4567-e89b-12d3-a456-426614174000';
      mockApiClient.get.mockResolvedValue({ data: mockCreditCard });

      const result = await getCreditCard(cardId);

      expect(mockApiClient.get).toHaveBeenCalledWith(`/credit-cards/${cardId}`);
      expect(result).toEqual(mockCreditCard);
    });
  });

  describe('createCreditCard', () => {
    it('deve criar um novo cartão de crédito', async () => {
      const newCardData = {
        name: 'New Card',
        brand: 'mastercard' as const,
        last_four_digits: '5678',
        expiration_month: 6,
        expiration_year: 2026,
        credit_limit: 3000,
        current_balance: 0,
        due_day: 20,
        is_active: true,
      };

      mockApiClient.post.mockResolvedValue({ data: mockCreditCard });

      const result = await createCreditCard(newCardData);

      expect(mockApiClient.post).toHaveBeenCalledWith('/credit-cards', newCardData);
      expect(result).toEqual(mockCreditCard);
    });
  });

  describe('updateCreditCard', () => {
    it('deve atualizar um cartão existente', async () => {
      const cardId = '123e4567-e89b-12d3-a456-426614174000';
      const updateData = {
        name: 'Updated Card',
        current_balance: 2000,
      };

      const updatedCard = { ...mockCreditCard, ...updateData };
      mockApiClient.put.mockResolvedValue({ data: updatedCard });

      const result = await updateCreditCard(cardId, updateData);

      expect(mockApiClient.put).toHaveBeenCalledWith(`/credit-cards/${cardId}`, updateData);
      expect(result).toEqual(updatedCard);
    });
  });

  describe('deleteCreditCard', () => {
    it('deve deletar um cartão de crédito', async () => {
      const cardId = '123e4567-e89b-12d3-a456-426614174000';
      mockApiClient.delete.mockResolvedValue({});

      await deleteCreditCard(cardId);

      expect(mockApiClient.delete).toHaveBeenCalledWith(`/credit-cards/${cardId}`);
    });
  });

  describe('getAvailableCredit', () => {
    it('deve buscar o crédito disponível de um cartão', async () => {
      const cardId = '123e4567-e89b-12d3-a456-426614174000';
      const mockResponse = {
        credit_card_id: cardId,
        available_credit: 4000,
        credit_limit: 5000,
        current_balance: 1000,
      };

      mockApiClient.get.mockResolvedValue({ data: mockResponse });

      const result = await getAvailableCredit(cardId);

      expect(mockApiClient.get).toHaveBeenCalledWith(`/credit-cards/${cardId}/available-credit`);
      expect(result).toEqual(mockResponse);
    });
  });
});

