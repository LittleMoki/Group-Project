import { EmptyState, VStack } from '@chakra-ui/react'
import React from 'react'
import { LuShoppingCart } from 'react-icons/lu'

const EmptyStateComponent = ({ title }) => {
	return (
		<EmptyState.Root>
			<EmptyState.Content>
				<EmptyState.Indicator>
					<LuShoppingCart />
				</EmptyState.Indicator>
				<VStack textAlign='center'>
					<EmptyState.Title>{title}</EmptyState.Title>
				</VStack>
			</EmptyState.Content>
		</EmptyState.Root>
	)
}

export default EmptyStateComponent
