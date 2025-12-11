import { Navigate } from 'react-router-dom'
import { useAuth } from './services/useAuth'
import Loading from './ui/Loading'

const ProtectedRoute = ({ children }) => {
	const { isAuthenticated, isAdmin, isLoading } = useAuth()

	if (isLoading) {
		return <Loading />
	}

	if (!isAuthenticated) {
		return <Navigate to='/' />
	}

	return isAdmin ? <Navigate to='/admin' /> : children
}

export default ProtectedRoute
