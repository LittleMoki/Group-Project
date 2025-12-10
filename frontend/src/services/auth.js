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
		throw new Error(errorData.message || 'Login failed')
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
		throw new Error(errorData.message || 'Registration failed')
	}

	return response.json()
}