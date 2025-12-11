import { createListCollection, Select } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useMemo } from 'react'
import { Toaster, toaster } from '../components/ui/toaster'
import { updateCardStatus } from '../services/cards'

const AdminCardsManageButton = ({ cardId, currentStatus }) => {
	const queryClient = useQueryClient()

	const statuses = [
		{ label: 'Active', value: 'ACTIVE' },
		{ label: 'Blocked', value: 'BLOCKED' },
	]

	const mutation = useMutation({
		mutationFn: updateCardStatus,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			toaster.create({
				title: 'Success',
				description: 'Card status updated successfully.',
				type: 'success',
			})
		},
		onError: error => {
			toaster.create({
				title: 'Update Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const collection = useMemo(() => {
		return createListCollection({ items: statuses })
	}, [])

	const handleStatusChange = details => {
		const newStatus = details.value[0]
		if (newStatus) {
			mutation.mutate({ id: cardId, status: newStatus })
		}
	}

	return (
		<>
			<Toaster />
			<Select.Root
				collection={collection}
				size='sm'
				onValueChange={handleStatusChange}
				disabled={mutation.isPending}
				defaultValue={[currentStatus]}
			>
				<Select.Control>
					<Select.Trigger>
						<Select.ValueText />
					</Select.Trigger>
				</Select.Control>
				<Select.Positioner>
					<Select.Content>
						{statuses.map(status => (
							<Select.Item item={status} key={status.value}>
								<Select.ItemText>{status.label}</Select.ItemText>
								<Select.ItemIndicator />
							</Select.Item>
						))}
					</Select.Content>
				</Select.Positioner>
			</Select.Root>
		</>
	)
}

export default AdminCardsManageButton
