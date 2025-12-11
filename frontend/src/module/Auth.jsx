import { Card, Tabs } from '@chakra-ui/react'
import Login from '../components/Login'
import Registration from '../components/Registration'

const Auth = () => {
	return (
		<Card.Root
			maxW='400px'
			bg='none'
			border='none'
			h='100vh'
			justifyContent='center'
			mx='auto'
			p={5}
		>
			<Tabs.Root defaultValue='registaration' variant='plain'>
				<Tabs.List bg='bg.muted' rounded='l3' p='1'>
					<Tabs.Trigger value='registaration'>Sign Up</Tabs.Trigger>
					<Tabs.Trigger value='login'>Sign In</Tabs.Trigger>
					<Tabs.Indicator rounded='l2' />
				</Tabs.List>
				<Tabs.Content value='login'>
					<Login />
				</Tabs.Content>
				<Tabs.Content value='registaration'>
					<Registration />
				</Tabs.Content>
			</Tabs.Root>
		</Card.Root>
	)
}

export default Auth
