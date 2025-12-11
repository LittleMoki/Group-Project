import { Navigate } from 'react-router-dom'
import Cookies from 'js-cookie'

const GuestRoute = ({ children }) => {
	const token = Cookies.get('accessToken')

	return token ? <Navigate to='/dashboard/profile' /> : children
}

export default GuestRoute
