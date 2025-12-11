import Cookies from 'js-cookie'
import { jwtDecode } from 'jwt-decode'
import { useMemo } from 'react'

export const useAuth = () => {
	const token = Cookies.get('accessToken')

	const user = useMemo(() => {
		if (!token) return null
		try {
			return jwtDecode(token)
		} catch (error) {
			console.error('Failed to decode JWT token:', error)
			return null
		}
	}, [token])

	return { user, isAuthenticated: !!user, isAdmin: user?.role === 'ADMIN' }
}