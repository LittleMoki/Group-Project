import { Box, Spinner } from '@chakra-ui/react'
import React from 'react'

const Loading = () => {
	return (
		<Box display='flex' justifyContent='center' alignItems='center' h='100%'>
			<Spinner size='xl' />
		</Box>
	)
}

export default Loading
