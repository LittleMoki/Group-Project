import {
	Box,
	Button,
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
import { fetchCards } from '../services/cards'
import Error from '../ui/Error'
import Loading from '../ui/Loading'
import CreateCardButton from '../ui/CreateCardButton'
import DeleteCard from '../ui/DeleteCard'
import CardTransferButton from '../ui/CardTransferButton'

const Cards = () => {
	const [currentPage, setCurrentPage] = useState(1)
	const pageSize = 5

	const { data, isLoading, isError, error } = useQuery({
		queryKey: ['cards'],
		queryFn: fetchCards,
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
				<Heading>Cards</Heading>
				<Flex gap={4}>
					<CardTransferButton data={data} />
					<CreateCardButton />
				</Flex>
			</Flex>
			<Table.Root striped>
				<Table.Header>
					<Table.Row>
						<Table.ColumnHeader textAlign='center'>Balance</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>Status</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							Card Number
						</Table.ColumnHeader>
						<Table.ColumnHeader textAlign='center'>
							{/* Card Number */}
						</Table.ColumnHeader>
					</Table.Row>
				</Table.Header>
				<Table.Body h='305px'>
					{paginatedData.map(card => (
						<Table.Row key={card.id}>
							<Table.Cell textAlign='center'>{card.balance}</Table.Cell>
							<Table.Cell textAlign='center'>{card.status}</Table.Cell>
							<Table.Cell textAlign='center'>{card.card_number}</Table.Cell>
							<Table.Cell textAlign='center'>
								<DeleteCard id={card.id} />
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

export default Cards
