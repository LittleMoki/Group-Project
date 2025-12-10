import {
	Alert,
	Box,
	Button,
	ButtonGroup,
	Flex,
	Heading,
	IconButton,
	Pagination,
	Spinner,
	Stack,
	Table,
} from '@chakra-ui/react'
import { useQuery } from '@tanstack/react-query'
import Cookies from 'js-cookie'
import { useState } from 'react'
import { LuChevronLeft, LuChevronRight } from 'react-icons/lu'
import GetCreditButton from './GetCreditButton'

const fetchCredits = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/credits/', {
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		throw new Error('Failed to fetch profile data')
	}

	return response.json()
}

const Credits = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const pageSize = 5

	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['credits'],
		queryFn: fetchCredits,
		// Данные считаются "свежими" в течение 5 минут, что предотвращает лишние запросы.
		// staleTime: 1000 * 60 * 5, // 5 минут
		// // Отключаем повторный запрос при фокусе на окне.
		// refetchOnWindowFocus: false,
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

	const startIndex = (currentPage - 1) * pageSize
	const endIndex = startIndex + pageSize
	const paginatedData = data.slice(startIndex, endIndex)

	return (
		<Stack>
			<Flex justifyContent='space-between' alignItems='center' px={3}>
				<Heading mt={6}>Credits</Heading>
				<GetCreditButton/>
			</Flex>
			<Table.Root>
				<Table.Header>
					<Table.Row>
						<Table.ColumnHeader textAlign='center'>Amount</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Month</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Status</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							Interest rate
						</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							Monthly payment
						</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							Current debt
						</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Time</Table.ColumnHeader>
					</Table.Row>
				</Table.Header>
				<Table.Body h='225px'>
					{paginatedData.map(credit => (
						<Table.Row key={credit.id}>
							<Table.Cell textAlign='center'>{credit.amount}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.months}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.status}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.interest_rate}</Table.Cell>
							<Table.Cell textAlign='center'>
								{credit.monthly_payment}
							</Table.Cell>
							<Table.Cell textAlign='center'>{credit.current_debt}</Table.Cell>
							<Table.Cell textAlign='center'>
								{new Date(credit.created_at).toLocaleString()}
							</Table.Cell>
						</Table.Row>
					))}
				</Table.Body>
			</Table.Root>

			<Box display='flex' justifyContent='center' w='full'>
				<Pagination.Root
					count={data.length}
					pageSize={pageSize}
					page={currentPage}
					onPageChange={details => setCurrentPage(details.page)}
				>
					<ButtonGroup variant='ghost' size='sm'>
						<Pagination.PrevTrigger asChild>
							<IconButton>
								<LuChevronLeft />
							</IconButton>
						</Pagination.PrevTrigger>

						<Pagination.Items
							render={page => (
								<IconButton variant={{ base: 'ghost', _selected: 'outline' }}>
									{page.value}
								</IconButton>
							)}
						/>

						<Pagination.NextTrigger asChild>
							<IconButton>
								<LuChevronRight />
							</IconButton>
						</Pagination.NextTrigger>
					</ButtonGroup>
				</Pagination.Root>
			</Box>
		</Stack>
	)
}

export default Credits
