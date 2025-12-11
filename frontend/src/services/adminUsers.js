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