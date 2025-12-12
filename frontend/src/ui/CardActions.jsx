import { Select, createListCollection } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import { useMemo, useRef } from 'react'
import { Toaster, toaster } from '../components/ui/toaster'
import { deleteCard } from '../services/cards'
import Deposit from './Deposit'
import Withdraw from './Withdraw'

const CardActions = ({ card }) => {
	const queryClient = useQueryClient()
	const triggerRef = useRef(null)

	const actions = useMemo(
		() => [
			{ label: 'Deposit', value: 'DEPOSIT' },
			{ label: 'Withdraw', value: 'WITHDRAW' },
			{ label: 'Delete', value: 'DELETE', disabled: card.balance > 0 },
		],
		[card.balance]
	)

	const collection = useMemo(() => {
		return createListCollection({ items: actions })
	}, [actions])

	const deleteMutation = useMutation({
		mutationFn: deleteCard,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			toaster.create({
				title: 'Success',
				description: 'Card deleted successfully.',
				type: 'success',
			})
		},
		onError: error => {
			toaster.create({
				title: 'Delete Failed',
				description: error.message,
				type: 'error',
			})
		},
	})

	const handleActionChange = details => {
		const action = details.value[0]
		if (!action) return

		switch (action) {
			case 'DEPOSIT':
				Deposit.open('form', {
					title: 'Deposit to Card',
					cardId: card.id,
					finalFocusRef: triggerRef,
				})
				break
			case 'WITHDRAW':
				Withdraw.open('form', {
					title: 'Withdraw from Card',
					cardId: card.id,
					finalFocusRef: triggerRef,
				})
				break
			case 'DELETE':
				deleteMutation.mutate({ id: card.id })
				break
			default:
				break
		}
	}

	return (
		<>
			<Toaster />
			<Select.Root
				collection={collection}
				size='sm'
				onValueChange={handleActionChange}
				disabled={deleteMutation.isPending}
			>
				<Select.Control>
					<Select.Trigger ref={triggerRef}>
						<Select.ValueText placeholder='Actions' />
					</Select.Trigger>
				</Select.Control>
				<Select.Positioner>
					<Select.Content>
						{actions.map(action => (
							<Select.Item item={action} key={action.value}>
								<Select.ItemText>{action.label}</Select.ItemText>
							</Select.Item>
						))}
					</Select.Content>
				</Select.Positioner>
			</Select.Root>
			<Deposit.Viewport />
			<Withdraw.Viewport />
		</>
	)
}

export default CardActions
