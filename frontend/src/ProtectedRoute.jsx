import { Navigate } from 'react-router-dom'
import { useAuth } from './services/useAuth'
import Loading from './ui/Loading'

const ProtectedRoute = ({ children }) => {
	const { isAuthenticated, isAdmin, isLoading } = useAuth()

	// 1. Пока идет проверка, показываем загрузчик, чтобы избежать моргания.
	if (isLoading) {
		return <Loading />
	}

	// 2. Если пользователь не аутентифицирован, перенаправляем на страницу входа.
	if (!isAuthenticated) {
		return <Navigate to='/' />
	}

	// 3. Если пользователь — админ, перенаправляем его в админ-панель.
	//    Обычным пользователям показываем защищенный контент (Dashboard).
	return isAdmin ? <Navigate to='/admin' /> : children
}

export default ProtectedRoute
