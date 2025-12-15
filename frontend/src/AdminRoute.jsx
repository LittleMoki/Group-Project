import { Navigate } from 'react-router-dom'
import { useAuth } from './services/useAuth'
import Loading from './ui/Loading'

const AdminRoute = ({ children }) => {
	const { isAuthenticated, isAdmin, isLoading } = useAuth()

	if (isLoading) {
		return <Loading />
	}

	if (!isAuthenticated || !isAdmin) {
		return <Navigate to='/' />
	}

	return children
}

export default AdminRoute
