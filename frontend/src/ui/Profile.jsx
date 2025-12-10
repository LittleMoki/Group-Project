import {
	Alert,
	Box,
	FormatNumber,
	Heading,
	RatingGroup,
	SimpleGrid,
	Spinner,
	Stat,
} from '@chakra-ui/react'
import { useQuery } from '@tanstack/react-query'
import Cookies from 'js-cookie'
// TODO: Добавить возможность редактирования профиля
const fetchProfile = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/profile/', {
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		throw new Error('Failed to fetch profile data')
	}

	return response.json()
}
// TODO Придумать еще по лучше чтобы при изминение данных оно обновляла их
export const Profile = () => {
	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['profile'],
		queryFn: fetchProfile,
		// Данные считаются "свежими" в течение 5 минут, что предотвращает лишние запросы.
		staleTime: 1000 * 60 * 5, // 5 минут
		// Отключаем повторный запрос при фокусе на окне.
		refetchOnWindowFocus: false,
	})

	if (isLoading) {
		return (
			<Box display='flex' justifyContent='center' alignItems='center' h='100%'>
				<Spinner size='xl' />
			</Box>
		)
	}

	if (isError) {
		return (
			<Alert.Root status='error'>
				<Alert.Indicator />
				<Alert.Content>
					<Alert.Title>Error</Alert.Title>
					<Alert.Description>{error.message}</Alert.Description>
				</Alert.Content>
			</Alert.Root>
		)
	}

	return (
		<Box p={8} maxW={600}>
			<Heading mb={6}>My Profile</Heading>
			<SimpleGrid columns={{ base: 1, md: 2 }} gap={10}>
				<Stat.Root>
					<Stat.Label>User Name</Stat.Label>
					<Stat.ValueText>{data.username}</Stat.ValueText>
				</Stat.Root>
				<Stat.Root>
					<Stat.Label>Email</Stat.Label>
					<Stat.ValueText>{data.email}</Stat.ValueText>
				</Stat.Root>
				<Stat.Root>
					<Stat.Label>Current Balance</Stat.Label>
					<Stat.ValueText>
						<FormatNumber
							value={Number(data.balance).toFixed(2)}
							style='currency'
							currency='USD'
						/>
					</Stat.ValueText>
				</Stat.Root>
				<Stat.Root>
					<Stat.Label>User Rating</Stat.Label>
					<Stat.ValueText gap={3}>
						{Number(data.rating).toFixed(0)}
						<RatingGroup.Root
							size='md'
							readOnly
							count={20}
							defaultValue={data.rating}
						>
							<RatingGroup.Control>
								{Array.from({ length: 20 }).map((_, index) => (
									<RatingGroup.Item key={index} index={index + 1}>
										<RatingGroup.ItemIndicator />
									</RatingGroup.Item>
								))}
							</RatingGroup.Control>
						</RatingGroup.Root>
					</Stat.ValueText>
				</Stat.Root>
				<Stat.Root>
					<Stat.Label>Account Status</Stat.Label>
					<Stat.ValueText>
						{data.is_locked ? 'Locked' : 'Active'}
					</Stat.ValueText>
				</Stat.Root>
			</SimpleGrid>
		</Box>
	)
}
