import { useQuery } from '@tanstack/react-query'
import { getUser } from './auth'

export const useAuth = () => {
	const { data: user, isLoading } = useQuery({
		queryKey: ['user'],
		queryFn: () => getUser(),
		staleTime: 5 * 60 * 1000, // 5 минут
		retry: false, // Не повторять запрос при ошибке (например, если токен истек)
		refetchOnWindowFocus: false, // Не запрашивать данные заново при фокусе на окне
	})

	return {
		user,
		isLoading,
		isAuthenticated: !!user,
		isAdmin: user?.role === 'ADMIN',
	}
}
