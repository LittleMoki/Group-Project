import { useQuery } from '@tanstack/react-query'
import { getUser } from './auth'

export const useAuth = () => {
	// Используем react-query для получения и кэширования данных пользователя.
	// staleTime: 5 * 60 * 1000 означает, что данные будут считаться "свежими" 5 минут,
	// и повторный запрос не будет делаться в течение этого времени.
	const { data: user, isLoading } = useQuery({
		queryKey: ['user'],
		queryFn: () => getUser()
	})

	// Возвращаем данные пользователя и производные состояния.
	// `!!user` превращает объект user или undefined в boolean.
	return {
		user,
		isLoading,
		isAuthenticated: !!user,
		isAdmin: user?.role === 'ADMIN',
	}
}
