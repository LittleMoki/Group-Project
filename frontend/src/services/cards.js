import Cookies from 'js-cookie'

export const fetchCards = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/cards/', {
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		throw new Error('Failed to fetch cards data')
	}

	return response.json()
}

export const updateCardStatus = async ({ id, status }) => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch(`/api/admin/cards/${id}/`, {
		method: 'PATCH',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify({ status }),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.detail || 'Failed to update card status')
	}

	return response.json()
}

export const deleteCard = async ({ id }) => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch(`/api/cards/${id}/`, {
		method: 'DELETE',
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Failed to delete card')
	}

	return response.json()
}

export const applyForCard = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/cards/', {
		method: 'POST',
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Failed to apply for a new card')
	}

	return response.json()
}

export 
const applyForTransfer = async creditData => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/cards/transfer/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify(creditData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(
			errorData.non_field_errors  || 'Failed to apply for credit'
		)
	}

	return response.json()
}