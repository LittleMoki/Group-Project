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
import Loading from './../ui/Loading'
import Error from './../ui/Error'
import { fetchProfile } from './../services/profile'
// TODO: Добавить возможность редактирования профиля
// TODO Придумать еще по лучше чтобы при изминение данных оно обновляла их
export const Profile = () => {
	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['profile'],
		queryFn: fetchProfile,
	})

	if (isLoading) {
		return <Loading />
	}

	if (isError) {
		return <Error message={error.message} />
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
						{Math.min(Number(data.rating), 100).toFixed(0)}
						<RatingGroup.Root
							size='md'
							readOnly
							count={5}
							defaultValue={(Math.min(data.rating, 100) / 100) * 5}
						>
							<RatingGroup.Control>
								{Array.from({ length: 5 }).map((_, index) => (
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
