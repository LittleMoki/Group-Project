import { createListCollection, Select } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useMemo } from 'react'
import { Toaster, toaster } from '../components/ui/toaster'
import { updateCreditStatus } from '../services/credits'

const AdminCreditButton = ({ creditId, currentStatus }) => {
	const queryClient = useQueryClient()

	// Определяем возможные статусы для выбора
	const statuses = [
		{ label: 'Approve', value: 'APPROVED' },
		{ label: 'Reject', value: 'REJECTED' },
	]

	const mutation = useMutation({
		mutationFn: updateCreditStatus,
		onSuccess: () => {
			// При успехе обновляем список кредитов
			queryClient.invalidateQueries({ queryKey: ['credits'] })
			toaster.create({
				title: 'Success',
				description: 'Credit status updated successfully.',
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
			mutation.mutate({ id: creditId, status: newStatus })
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
			>
				<Select.Control>
					<Select.Trigger>
						<Select.ValueText placeholder={currentStatus} />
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

export default AdminCreditButton
