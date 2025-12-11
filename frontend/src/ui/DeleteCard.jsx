import { deleteCard } from '../services/cards'
import { Button } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import React from 'react'
import { Toaster, toaster } from '../components/ui/toaster'

const DeleteCard = ({ id }) => {
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: deleteCard,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
			toaster.create({
				title: 'Delete Success',
				description: "Card deleted successfully.",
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

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({ id })
	}
	return (
		<Button onClick={handleSubmit} isLoading={mutation.isPending}>
			<Toaster />
			Delete Card
		</Button>
	)
}

export default DeleteCard
