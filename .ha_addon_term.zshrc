# Terminal setup
source /config/tools/aliases.zch
#apk add --update sshpass
apk add --update tcsh

# C-shell set up
export TAIS_HOME=/config
rm -rf /root/.cshrc
ln -s $TAIS_HOME/tais_personal_settings/my_cshrc.csh  /root/.cshrc
rm -rf /root/.gitconfig
ln -s $TAIS_HOME/tais_personal_settings/my_gitconfig  /root/.gitconfig
tcsh