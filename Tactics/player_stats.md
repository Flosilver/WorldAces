# Player Stats
These six core ratings drive how a player performs in matches.
*rhu* (round-half-up)

## ATT - Attack

Determines the efficiency of the player when spiking, dumping or sending the ball towards complicated places on the opposing side. The higher this stat, the higher the chances a given attack will score.

Obtained from sub-stats with:
> *ATT* = rhu( 0.55·spike + 0.20·max(power, quick) + 0.05·min(power, quick) + 0.10·back_attack + 0.05·attack + 0.05·awareness )

## BLK - Block

Determines the likelihood of the player to react to the opposing setter's plays and position themselves to block the attack. It dictates the chances of a player to participate in a blocking group and the chances that the block touch will result in the ball going back towards the attacker's side.

Obtained from sub-stats with:
> *BLK* = rhu( 0.65·block + 0.20·max(read_block, commit_block) + 0.05·min(read_block, commit_block) + 0.04·defense + 0.04·focus + 0.02·reflex )

## SRV - Serve

The higher this stat, the better the player will be at serving and the better serve types they will be able to perform. A high serve stat increases the chances of aces and of the receiver making a mistake or passing the ball poorly.

Obtained from sub-stats with:
> *SRV* = rhu( 0.85·serve + 0.075·awareness + 0.075·attack )

## RCV - Reception

The other defensive stat. It governs the player's ability to receive serves and attacks. The higher this stat, the higher the chances that the player will be able to react to tricky spikes and serves.

Obtained from sub-stats with:
> *RCV* = rhu( 0.75·reception + 0.15·bump + 0.055·defense + 0.015·overhand + 0.015·focus + 0.015·reflex )

## SET - Setting

Determines the quality of the pass a spiker will get. Setting encompasses all stats related to making a good play. A high setting stat not only sets the spiker up for success but also reduces the chances of blockers reacting accordingly.

Obtained from sub-stats with:
> *SET* = rhu( 0.75·setting + 0.10·overhand + 0.075·attack + 0.075·awareness )

## STA - Stamina

This stat governs your player's endurance. A low-stamina player will take less time to get exhausted, increasing the chances of them making mistakes. Low-stamina players also recover more slowly when on the bench. Coaches will be more likely to substitute an exhausted player based on your tiredness threshold setting.

Obtained from sub-stats with:
> *STA* = stamina