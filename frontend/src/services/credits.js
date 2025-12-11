import Cookies from 'js-cookie'

export const fetchCredits = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/credits/', {
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		throw new Error('Failed to fetch profile data')
	}

	return response.json()
}

export const payForCredit = async ({ id, amount, paymentType, card_id }) => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	let url = `/api/credits/${id}/pay/`
	const options = {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
	}

	if (paymentType === 'full') {
		url = `/api/credits/${id}/repay-full/`
		options.body = JSON.stringify({ card_id })
	} else {
		options.body = JSON.stringify({ amount, card_id })
	}

	const response = await fetch(url, options)

	if (!response.ok) {
		const errorData = await response.json()
		const errorMessage =
			errorData.error || errorData.message || 'Failed to pay for credit'
		// Для ошибок валидации бэкенд может возвращать объект с полями
		if (typeof errorData === 'object' && errorData.amount) {
			throw new Error(errorData.amount[0])
		}
		throw new Error(errorMessage)
	}

	return response.json()
}

export const applyForCredit = async creditData => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/credits/', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify(creditData),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Failed to apply for credit')
	}

	return response.json()
}

export const updateCreditStatus = async ({ id, status }) => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	// Используем PATCH, так как мы обновляем только одно поле
	const response = await fetch(`/api/admin/credits/${id}/`, {
		method: 'PATCH',
		headers: {
			'Content-Type': 'application/json',
			Authorization: `Bearer ${token}`,
		},
		body: JSON.stringify({ status }),
	})

	if (!response.ok) {
		const errorData = await response.json()
		throw new Error(errorData.error || 'Failed to update credit status')
	}

	return response.json()
}
