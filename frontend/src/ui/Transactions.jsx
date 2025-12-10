import {
	Alert,
	Box,
	ButtonGroup,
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

const fetchTransactions = async () => {
	const token = Cookies.get('accessToken')
	if (!token) {
		throw new Error('Not authenticated')
	}

	const response = await fetch('/api/transactions/', {
		headers: {
			Authorization: `Bearer ${token}`,
		},
	})

	if (!response.ok) {
		throw new Error('Failed to fetch profile data')
	}

	return response.json()
}

const Transactions = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const pageSize = 5

	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['transactions'],
		queryFn: fetchTransactions,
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
			<Heading mt={6}>Transactions</Heading>
			<Table.Root>
				<Table.Header>
					<Table.Row>
						<Table.ColumnHeader textAlign='center'>Type</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Amount</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Status</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Time</Table.ColumnHeader>
					</Table.Row>
				</Table.Header>
				<Table.Body h='225px'>
					{paginatedData.map(transactions => (
						<Table.Row key={transactions.id}>
							<Table.Cell textAlign='center'>{transactions.type}</Table.Cell>
							<Table.Cell textAlign='center'>{transactions.amount}</Table.Cell>
							<Table.Cell textAlign='center'>{transactions.status}</Table.Cell>
							<Table.Cell textAlign='center'>
								{new Date(transactions.timestamp).toLocaleString()}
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

export default Transactions
