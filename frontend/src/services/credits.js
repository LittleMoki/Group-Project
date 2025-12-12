import { apiClient } from './apiClient'

export const fetchCredits = async () => {
	return apiClient('/credits/')
}

export const payCreditPartially = async ({ id, amount, card_id }) => {
	return apiClient(`/credits/${id}/pay/`, {
		body: { amount, card_id },
	})
}

export const payCreditInFull = async ({ id, card_id }) => {
	return apiClient(`/credits/${id}/repay-full/`, {
		body: { card_id },
	})
}

export const applyForCredit = async creditData => {
	return apiClient('/credits/', {
		body: creditData,
	})
}

export const updateCreditStatus = async ({ id, status }) => {
	return apiClient(`/admin/credits/${id}/`, {
		method: 'PATCH',
		body: { status },
	})
}
