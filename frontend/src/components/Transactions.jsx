import {
	Box,
	ButtonGroup,
	Heading,
	IconButton,
	Pagination,
	Stack,
	Table,
} from '@chakra-ui/react'
import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { LuChevronLeft, LuChevronRight } from 'react-icons/lu'
import { fetchTransactions } from '../services/transactions'
import Error from '../ui/Error'
import Loading from '../ui/Loading'
import EmptyStateComponent from '@/ui/EmptyState'

const Transactions = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const pageSize = 5

	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['transactions'],
		queryFn: fetchTransactions,
	})

	if (isLoading) {
		return <Loading />
	}

	if (isError) {
		return <Error message={error.message} />
	}

	const startIndex = (currentPage - 1) * pageSize
	const endIndex = startIndex + pageSize
	const paginatedData = data.slice(startIndex, endIndex)

	return (
		<Stack>
			<Heading mt={6}>Transactions</Heading>
			<Table.Root striped>
				<Table.Header>
					{paginatedData.length > 0 && <Table.Row>
						<Table.ColumnHeader textAlign='center'>Type</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Amount</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Status</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Comment</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Time</Table.ColumnHeader>
					</Table.Row>}
				</Table.Header>
				<Table.Body h='225px'>
					{paginatedData.length > 0 ? paginatedData.map(transactions => (
						<Table.Row key={transactions.id}>
							<Table.Cell textAlign='center'>{transactions.type}</Table.Cell>
							<Table.Cell textAlign='center'>{transactions.amount}</Table.Cell>
							<Table.Cell textAlign='center'>{transactions.status}</Table.Cell>
							<Table.Cell textAlign='center'>
								{transactions.comments}
							</Table.Cell>
							<Table.Cell textAlign='center'>
								{new Date(transactions.timestamp).toLocaleString()}
							</Table.Cell>
						</Table.Row>
					)):
						<EmptyStateComponent title='No transactions found' />
					}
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
