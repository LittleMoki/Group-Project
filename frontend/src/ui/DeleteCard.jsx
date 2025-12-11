import { deleteCard } from '../services/cards'
import { Button } from '@chakra-ui/react'
import { useMutation, useQueryClient } from '@tanstack/react-query'
import React from 'react'

const DeleteCard = ({ id }) => {
	const queryClient = useQueryClient()

	const mutation = useMutation({
		mutationFn: deleteCard,
		onSuccess: () => {
			queryClient.invalidateQueries({ queryKey: ['cards'] })
		},
		onError: error => {
			console.error('Error applying for cards:', error)
		},
	})

	const handleSubmit = e => {
		e.preventDefault()
		mutation.mutate({ id })
	}
	return (
		<Button onClick={handleSubmit} isLoading={mutation.isPending}>
			Delete Card
		</Button>
	)
}

export default DeleteCard
