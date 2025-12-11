import Cookies from 'js-cookie'

export const loginUser = async userData => {
	const response = await fetch('/api/login/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(userData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Login failed')
	}

	return response.json()
}

export const registerUser = async userData => {
	const response = await fetch('/api/register/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(userData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Registration failed')
	}

	return response.json()
}

export const getUser = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	// Используем правильный эндпоинт /api/profile/ для получения данных текущего пользователя.
	// Он не требует ID в URL, так как определяет пользователя по токену.
	const response = await fetch(`/api/profile/`, {
		method: 'GET',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'User info failed')
	} 

	return response.json()
}
