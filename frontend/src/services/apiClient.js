import Cookies from 'js-cookie'

/**
 * Централизованный клиент для выполнения запросов к API.
 * @param {string} endpoint - Конечная точка API (например, '/cards/').
 * @param {object} options - Опции для fetch.
 * @param {object} options.body - Тело запроса.
 * @param {boolean} options.isPublic - Указывает, является ли эндпоинт публичным (не требует токен).
 * @param {object} options.customConfig - Дополнительные конфигурации для fetch.
 * @returns {Promise<any>} - Результат запроса.
 */
export const apiClient = async (
	endpoint,
	{ body, isPublic = false, ...customConfig } = {}
) => {
	const token = Cookies.get('accessToken')
	if (!token && !isPublic) {
		return Promise.reject(new Error('Not authenticated'))
	}

	const headers = {
		'Content-Type': 'application/json',
	}
	if (token) {
		headers.Authorization = `Bearer ${token}`
	}

	const config = {
		method: body ? 'POST' : 'GET',
		...customConfig,
		headers: {
			...headers,
			...customConfig.headers,
		},
	}

	if (body) {
		config.body = JSON.stringify(body)
	}

	const response = await fetch(`/api${endpoint}`, config)

	if (!response.ok) {
		const errorData = await response.json().catch(() => ({}))
		const errorMessage =
			Object.values(errorData).flat().join(' ') || 'An unknown error occurred'
		return Promise.reject(new Error(errorMessage))
	}

	return response.json()
}
