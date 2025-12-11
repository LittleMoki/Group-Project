import { Navigate } from 'react-router-dom'
import { useAuth } from './services/useAuth'

const AdminRoute = ({ children }) => {
	const { isAuthenticated, isAdmin, isLoading } = useAuth()

	if (isLoading) {
		return null
	}

	if (!isAuthenticated || !isAdmin) {
		return <Navigate to='/' />
	}

	return children
}

export default AdminRoute
