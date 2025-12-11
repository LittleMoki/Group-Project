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

export const applyForCard = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/cards/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Failed to apply for card')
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
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Failed to delete for card')
	}

	return response.json()
}
