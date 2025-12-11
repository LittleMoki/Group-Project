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
import { fetchAdminUsers } from '../services/adminUsers'
import AdminStatusManager from '../ui/AdminStatusManager'
import Error from '../ui/Error'
import Loading from '../ui/Loading'

const AdminUsers = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const pageSize = 5

	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['usersAdmin'],
		queryFn: fetchAdminUsers,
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
			<Heading mt={6}>Users</Heading>
			<Table.Root striped>
				<Table.Header>
					<Table.Row>
						<Table.ColumnHeader textAlign='center'>
							User Name
						</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Email</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Role</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Balance</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							Is locked
						</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Rating</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							Status manager
						</Table.ColumnHeader>
					</Table.Row>
				</Table.Header>
				<Table.Body h='225px'>
					{paginatedData
						.filter(user => user.role === 'USER')
						.map(user => (
							<Table.Row key={user.id}>
								<Table.Cell textAlign='center'>{user.username}</Table.Cell>
								<Table.Cell textAlign='center'>{user.email}</Table.Cell>
								<Table.Cell textAlign='center'>{user.role}</Table.Cell>
								<Table.Cell textAlign='center'>{user.balance}</Table.Cell>
								<Table.Cell textAlign='center'>
									{user.is_locked ? 'Locked' : 'Active'}
								</Table.Cell>
								<Table.Cell textAlign='center'>{user.rating}</Table.Cell>
								<Table.Cell >
									<AdminStatusManager
										userId={user.id}
										isLocked={user.is_locked}
									/>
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

export default AdminUsers
