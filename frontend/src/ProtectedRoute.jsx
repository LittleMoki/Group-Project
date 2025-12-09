import Cookies from 'js-cookie'
import { Navigate } from 'react-router-dom'

const ProtectedRoute = ({ children }) => {
	// Проверяем, есть ли токен в cookie
	const token = Cookies.get('accessToken')

	// Если токена нет, перенаправляем на страницу логина
	if (!token) {
		return <Navigate to='/login' replace />
	}

	// Если токен есть, отображаем дочерний компонент (например, Dashboard)
	return children
}

export default ProtectedRoute
