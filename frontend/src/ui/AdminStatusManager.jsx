import { createListCollection, Select } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useMemo } from 'react'
import { Toaster, toaster } from '../components/ui/toaster'
import { updateUserStatus } from '../services/adminUsers'

const AdminStatusManager = ({ userId, isLocked }) => {
	const queryClient = useQueryClient()

	const statuses = [
		{ label: 'Active', value: false },
		{ label: 'Locked', value: true },
	]

	const mutation = useMutation({
		mutationFn: updateUserStatus,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['usersAdmin'] })
			toaster.create({
				title: 'Success',
				description: 'User status updated successfully.',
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
		if (newStatus !== undefined) {
			mutation.mutate({ id: userId, is_locked: newStatus })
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
				defaultValue={[isLocked]}
			>
				<Select.Control>
					<Select.Trigger>
						<Select.ValueText />
					</Select.Trigger>
				</Select.Control>
				<Select.Positioner>
					<Select.Content>
						{statuses.map(status => (
							<Select.Item item={status} key={String(status.value)}>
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

export default AdminStatusManager
