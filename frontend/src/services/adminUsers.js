import Cookies from 'js-cookie'

export const fetchAdminUsers = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/users/', {
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		throw new Error('Failed to fetch users data')
	}

	return response.json()
}

export const updateUserStatus = async ({ id, is_locked }) => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch(`/api/users/${id}/`, {
		method: 'PATCH',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify({ is_locked }),
	})

	if (!response.ok) {
		const errorData = await response.json()
		// DRF часто возвращает ошибки в поле 'detail'
		throw new Error(errorData.detail || 'Failed to update user status')
	}

	return response.json()
}