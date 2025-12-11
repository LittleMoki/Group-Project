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
import { useMemo, useState } from 'react'
import { LuChevronLeft, LuChevronRight } from 'react-icons/lu'
import { fetchCredits } from '../services/credits'
import { useAuth } from '../services/useAuth'
import AdminCreditButton from '../ui/AdminCreditButton'
import CreditPayButton from '../ui/CreditPayButton'
import Error from '../ui/Error'
import GetCreditButton from '../ui/GetCreditButton'
import Loading from '../ui/Loading'

const Credits = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const { user } = useAuth()
	const pageSize = 5

	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['credits'],
		queryFn: fetchCredits,
	})

	// Фильтруем данные: для админа показываем только PENDING, для пользователя - все.
	// useMemo должен быть вызван до любых условных возвратов.
	const filteredData = useMemo(() => {
		if (!data) return []
		if (user?.role === 'ADMIN') {
			return data.filter(credit => credit.status === 'PENDING')
		}
		// For regular users, sort the data
		return [...data].sort((a, b) => {
			const statusOrder = {
				ACTIVE: 1,
				OVERDUE: 1,
				PENDING: 2,
				PAID: 3,
				REJECTED: 3,
			}
			const aOrder = statusOrder[a.status] || 99
			const bOrder = statusOrder[b.status] || 99
			return aOrder - bOrder
		})
	}, [data, user])

	if (isLoading) {
		return <Loading />
	}

	if (isError) {
		return <Error message={error.message} />
	}

	const startIndex = (currentPage - 1) * pageSize
	const endIndex = startIndex + pageSize
	const paginatedData = filteredData.slice(startIndex, endIndex)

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
				{user?.role === 'ADMIN' ? null : <GetCreditButton />}
			</Flex>
			<Table.Root striped>
				<Table.Header>
					<Table.Row>
						<Table.ColumnHeader textAlign='center'>
							User Name
						</Table.ColumnHeader>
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
						{user?.role !== 'ADMIN' && (
							<Table.ColumnHeader textAlign='center'>Pay</Table.ColumnHeader>
						)}
						{user?.role === 'ADMIN' && (
							<Table.ColumnHeader textAlign='center'>
								Aprovement / Reject
							</Table.ColumnHeader>
						)}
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
							{user?.role !== 'ADMIN' && (
								<Table.Cell textAlign='center'>
									{credit.status === 'ACTIVE' || credit.status === 'OVERDUE' ? (
										<CreditPayButton id={credit.id} />
									) : (
										credit.status.charAt(0).toUpperCase() +
										credit.status.slice(1).toLowerCase()
									)}
								</Table.Cell>
							)}
							{user?.role === 'ADMIN' && (
								<Table.Cell textAlign='center'>
									{credit.status === 'PENDING' ? (
										<AdminCreditButton
											creditId={credit.id}
											currentStatus={credit.status}
										/>
									) : null}
								</Table.Cell>
							)}
						</Table.Row>
					))}
				</Table.Body>
			</Table.Root>

			<Box display='flex' justifyContent='center' w='full'>
				<Pagination.Root
					count={filteredData.length}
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
