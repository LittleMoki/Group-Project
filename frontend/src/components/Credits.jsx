import {
	Box,
	ButtonGroup,
	Flex,
	Heading,
	IconButton,
	Pagination,
	Stack,
	Table,
} from '@chakra-ui/react'
import { useQuery } from '@tanstack/react-query'
import { useState } from 'react'
import { LuChevronLeft, LuChevronRight } from 'react-icons/lu'
import { fetchCredits } from '../services/credits'
import CreditPayButton from '../ui/CreditPayButton'
import Error from '../ui/Error'
import GetCreditButton from '../ui/GetCreditButton'
import Loading from '../ui/Loading'

const Credits = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const pageSize = 5

		const { data, isLoading, isError, error } = useQuery({
			queryKey: ['credits'],
			queryFn: fetchCredits,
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
			<Flex
				display='flex'
				justifyContent='space-between'
				alignItems='center'
				px={3}
				py={6}
			>
				<Heading>Credits</Heading>
				<GetCreditButton />
			</Flex>
			<Table.Root striped>
				<Table.Header>
					<Table.Row>
						<Table.ColumnHeader textAlign='center'>User Name</Table.ColumnHeader>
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
						<Table.ColumnHeader textAlign='center'>Pay</Table.ColumnHeader>
					</Table.Row>
				</Table.Header>
				<Table.Body h='305px'>
					{paginatedData.map(credit => (
						<Table.Row key={credit.id}>
							<Table.Cell textAlign='center'>{credit.user}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.amount}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.months}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.status}</Table.Cell>
							<Table.Cell textAlign='center'>{credit.interest_rate}</Table.Cell>
							<Table.Cell textAlign='center'>
								{credit.monthly_payment
									? credit.monthly_payment
									: credit.status}
							</Table.Cell>
							<Table.Cell textAlign='center'>{credit.current_debt}</Table.Cell>
							<Table.Cell textAlign='center'>
								{new Date(credit.created_at).toLocaleString()}
							</Table.Cell>
							<Table.Cell textAlign='center'>
								{credit.status === 'ACTIVE' || credit.status === 'OVERDUE' ? (
									<CreditPayButton id={credit.id} />
								) : (
									credit.status.charAt(0).toUpperCase() +
									credit.status.slice(1).toLowerCase()
								)}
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
