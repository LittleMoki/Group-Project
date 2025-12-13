const API_URL = 'http://127.0.0.1:8000/api' // Убедитесь, что это правильный URL вашего бэкенда

/**
 * Отправляет учетные данные пользователя на бэкенд для входа.
 * @param {object} credentials - Объект с именем пользователя и паролем.
 * @param {string} credentials.username - Имя пользователя.
 * @param {string} credentials.password - Пароль.
 * @returns {Promise<object>} - Промис, который разрешается с данными ответа (включая токен).
 */
export const loginUser = async credentials => {
	const response = await fetch(`${API_URL}/login/`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(credentials),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.detail || errorData.error || 'Failed to login')
	}

	return response.json()
}

/**
 * Отправляет данные нового пользователя на бэкенд для регистрации.
 * @param {object} userData - Объект с данными пользователя.
 * @param {string} userData.username - Имя пользователя.
 * @param {string} userData.email - Email.
 * @param {string} userData.password - Пароль.
 * @returns {Promise<object>} - Промис, который разрешается с данными ответа (включая токен).
 */
export const registerUser = async userData => {
	const response = await fetch(`${API_URL}/register/`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify(userData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		const errorMessage = Object.values(errorData).flat().join(' ')
		throw new Error(errorMessage.error || 'Failed to register')
	}

	return response.json()
}
