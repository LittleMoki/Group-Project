import { Navigate } from 'react-router-dom'
import { useAuth } from './services/useAuth'

const AdminRoute = ({ children }) => {
	const { isAuthenticated, isAdmin, isLoading } = useAuth()

	// Пока идет проверка аутентификации, ничего не рендерим (или показываем спиннер).
	// Это предотвращает преждевременное перенаправление.
	if (isLoading) {
		return null // или <LoadingSpinner />
	}

	// Если проверка завершена, и пользователь не админ (или не аутентифицирован),
	// перенаправляем его.
	if (!isAuthenticated || !isAdmin) {
		return <Navigate to='/' />
	}

	// Если все проверки пройдены, показываем защищенный контент.
	return children
}

export default AdminRoute
