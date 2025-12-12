import { apiClient } from './apiClient'

export const fetchCards = async () => {
	return apiClient('/cards/')
}

export const updateCardStatus = async ({ id, status }) => {
	return apiClient(`/admin/cards/${id}/`, {
		method: 'PATCH',
		body: { status },
	})
}

export const deleteCard = async ({ id }) => {
	return apiClient(`/cards/${id}/`, {
		method: 'DELETE',
	})
}

export const applyForCard = async () => {
	return apiClient('/cards/', { method: 'POST' })
}

export const applyForTransfer = async creditData => {
	return apiClient('/cards/transfer/', {
		body: creditData,
	})
}

export const depositToCard = async ({ card_id, amount }) => {
	return apiClient('/deposit/', {
		body: { card_id, amount },
	})
}

export const withdrawFromCard = async ({ card_id, amount }) => {
	return apiClient('/withdraw/', {
		body: { card_id, amount },
	})
}
