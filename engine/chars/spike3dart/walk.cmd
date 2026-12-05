[Command]
name = "holdfwd"
command = /$F
time = 1
[Command]
name = "holdback"
command = /$B
time = 1
[Command]
name = "punch"
command = x
time = 1
[Statedef -1]
[State -1, punch]
type = ChangeState
triggerall = command = "punch"
triggerall = statetype = S
trigger1 = ctrl
value = 200
